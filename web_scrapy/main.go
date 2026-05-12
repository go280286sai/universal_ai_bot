package main

import (
	"log"
	"net/http"
	"sync"

	"github.com/gin-gonic/gin"
)

var wait = sync.WaitGroup{}

func getting(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"server": "running"})
}

func posting(c *gin.Context) {
	url := "https://auto.ria.com/uk/search/?search_type=1&category=1&abroad=0&customs_cleared=1"
	wait.Add(1)
	go GetAuto(url, &wait)
	wait.Wait()

	resp, err := http.Get("http://localhost:8000/api/v1/update/")
	if err != nil {
		log.Println("Ошибка запроса:", err)
		c.JSON(http.StatusInternalServerError, gin.H{"status": false})
		return
	}
	defer resp.Body.Close()

	log.Println("Код ответа:", resp.StatusCode)

	c.JSON(http.StatusOK, gin.H{"status": true})
}

func main() {
	router := gin.Default()
	router.GET("/", getting)
	router.POST("/update", posting)

	err := router.Run(":5000")
	if err != nil {
		log.Fatal(err)
	}
}
