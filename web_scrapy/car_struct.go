package main

type Car struct {
	Title            string `json:"title"`
	Year             string `json:"year"`
	URL              string `json:"url"`
	ShortDescription string `json:"short_description"`
	Price            int    `json:"price"`
	City             string `json:"city"`
	Distance         string `json:"distance"`
	Gearbox          string `json:"gearbox"`
	TypeFuel         string `json:"type_fuel"`
	Context          string `json:"context"`
	FullDescription  string `json:"full_description"`
}
