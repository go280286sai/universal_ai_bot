package main

import (
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"time"

	"github.com/PuerkitoBio/goquery"
	amqp "github.com/rabbitmq/amqp091-go"
)

func failOnError(err error, msg string) {
	if err != nil {
		log.Panicf("%s: %s", msg, err)
	}
}

func GetAuto(url string, group *sync.WaitGroup) {
	defer group.Done()
	start := time.Now()

	baseURL := url
	n := 5

	carChan := make(chan Car, n*20)
	var wg sync.WaitGroup

	for i := 1; i <= n; i++ {
		wg.Add(1)
		go func(page int) {
			defer wg.Done()
			pageURL := fmt.Sprintf("%s&page=%d", baseURL, page)

			if _, err := scrapePage(pageURL, carChan); err != nil {
				log.Printf("Ошибка при обработке страницы %d: %v", page, err)
			}
		}(i)

		if i%100 == 0 {
			time.Sleep(5 * time.Second)
		}
	}
	wg.Wait()
	close(carChan)

	conn, err := amqp.Dial("amqp://guest:guest@localhost:5672/")
	failOnError(err, "Failed to connect to RabbitMQ")
	defer conn.Close()

	rmqChannel, err := conn.Channel()
	failOnError(err, "Failed to open a channel")
	defer rmqChannel.Close()

	_, err = rmqChannel.QueueDeclare(
		"autoria",
		true,
		false,
		false,
		false,
		amqp.Table{amqp.QueueTypeArg: amqp.QueueTypeQuorum},
	)
	failOnError(err, "Failed to declare a queue")

	var count int
	for car := range carChan {
		count++
		obj, err := json.Marshal(car)
		if err != nil {
			log.Printf("Ошибка сериализации: %v", err)
			continue
		}

		err = rmqChannel.Publish(
			"",        // exchange
			"autoria", // routing key (queue name)
			false,     // mandatory
			false,     // immediate
			amqp.Publishing{
				ContentType: "application/json",
				Body:        obj,
			},
		)
		if err != nil {
			log.Printf("Ошибка записи в RabbitMQ: %v", err)
		}
	}
	rmqChannel.Publish(
		"",        // exchange
		"autoria", // routing key (queue name)
		false,     // mandatory
		false,     // immediate
		amqp.Publishing{ContentType: "text", Body: []byte("quite")},
	)
	duration := time.Since(start)
	log.Printf("Всего собрано: %d объявлений", count)
	log.Printf("Время выполнения: %.2f секунд", duration.Seconds())
}

func scrapePage(url string, ch chan Car) (bool, error) {
	resp, err := http.Get(url)
	if err != nil {
		return false, err
	}
	defer func(Body io.ReadCloser) {
		err := Body.Close()
		if err != nil {
			log.Printf("Close file error: %v", err)
		}
	}(resp.Body)

	if resp.StatusCode != 200 {
		return false, fmt.Errorf("статус %d", resp.StatusCode)
	}

	doc, err := goquery.NewDocumentFromReader(resp.Body)
	if err != nil {
		return false, err
	}

	doc.Find("div.gap-32.items-list>a").Each(func(i int, s *goquery.Selection) {
		title := strings.TrimSpace(s.Find("div.common-text.size-16-20.titleS.fw-bold.mb-4").Text())
		if title == "" {
			return
		}
		yearParts := strings.Split(title, " ")
		lastPart := yearParts[len(yearParts)-1]
		year := ""
		if len(lastPart) == 4 && regexp.MustCompile(`^\d{4}$`).MatchString(lastPart) {
			year = lastPart
		}
		href, _ := s.Attr("href")
		fullURL := "https://auto.ria.com" + href

		description := strings.TrimSpace(s.Find("div.common-text.size-14-16.ellipsis-1.mb-8").Text())

		priceUSD := strings.TrimSpace(s.Find("span.common-text.titleM.c-green").Text())
		var priceInt int
		if priceUSD != "" {
			priceUSD = strings.ReplaceAll(priceUSD, "\u00a0", "")
			priceUSD = strings.ReplaceAll(priceUSD, "$", "")
			priceUSD = strings.TrimSpace(priceUSD)
			priceInt, _ = strconv.Atoi(priceUSD)
		}

		blocks := s.Find("span.common-text.ellipsis-1.body")

		var distance, gearbox, typeFuel, city string

		if blocks.Length() > 0 {
			distance = strings.TrimSpace(blocks.Eq(0).Text())
		}
		if blocks.Length() > 1 {
			gearbox = strings.TrimSpace(blocks.Eq(1).Text())
		}
		if blocks.Length() > 2 {
			typeFuel = strings.TrimSpace(blocks.Eq(2).Text())
		}
		if blocks.Length() > 3 {
			city = strings.TrimSpace(blocks.Eq(3).Text())
		}

		descriptionFull := strings.TrimSpace(s.Find("p.common-text.footnote.mt-12.ellipsis-1").Text())
		contexts := ""
		s.Find("div.structure-row.gap-8.mt-12.labels-wrapper").Find("span").Each(func(i int, s *goquery.Selection) {
			contexts += strings.TrimSpace(s.Text()) + " "
		})
		contexts = strings.TrimSpace(contexts)
		ch <- Car{
			Title:            title,
			Year:             year,
			URL:              fullURL,
			ShortDescription: description,
			Price:            priceInt,
			City:             city,
			Distance:         distance,
			Gearbox:          gearbox,
			TypeFuel:         typeFuel,
			FullDescription:  descriptionFull,
			Context:          contexts,
		}
	})

	return true, nil
}
