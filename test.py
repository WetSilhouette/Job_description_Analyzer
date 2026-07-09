import requests

link = "https://www.pracuj.pl/praca/youth-development-program-tester-ka-oprogramowania-staz-praktyki-m-k-d-poznan-28-czerwca-1956-r-406,oferta,1004938533?s=a9ae3ae4&searchId=MTc4MzQ5NjI2NjAyMS41MDE1"
response = requests.get(link)
print(response)