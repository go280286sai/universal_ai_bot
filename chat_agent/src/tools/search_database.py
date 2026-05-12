import sqlite3

from langchain_core.tools import tool


@tool
def get_data_from_database(query: str):
    """
    Function for querying the database to obtain information for further analysis
    table name: records
    columns name:
    title: title name <string>,
    url: url title <string>,
    short_description: short description title <string>,
    price_usd: price usd <number>,
    city: city name <string>,
    distance: How many kilometres has the car distance <string>,
    switch_resource: type of car gearbox<string>,
    type_fuel: type of fuel used by the car (petrol, diesel, electric) <string>,
    context additional information on sales <string>,
    description_full: complete description of the car sale, information <string>
    :param query:
    :return:
    """
    conn = sqlite3.connect("data.db")
    cur = conn.cursor()
    response = cur.executemany(query)
    return response