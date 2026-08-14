from news import get_company_news


news = get_company_news("TCS", 5)


for item in news:

    print("\nTITLE:")
    print(item["title"])

    print("DATE:")
    print(item["published"])

    print("LINK:")
    print(item["link"])