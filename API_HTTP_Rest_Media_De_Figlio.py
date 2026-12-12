import asyncio
import tornado.web
import tornado.escape
import json
from bson import ObjectId
from pymongo import AsyncMongoClient

client = AsyncMongoClient("mongodb://localhost:27017")
db = client["media_db"]
media_collection = db["media"]

class MediaHandler(tornado.web.RequestHandler):

    async def get(self):
        filter = {}
        response = {}
        title = self.get_query_argument("title", None)
        category = self.get_query_argument("category", None)
        genre = self.get_query_argument("genre", None)
        min_rating = self.get_query_argument("min_rating", None)

        if title:
            filter["title"] = title
        if category is not None:
            if category == "film" or category == "serie":
                filter["category"] = category
            else:
                self.set_status(400)
                self.write({"error": "Categoria diversa da 'film' o 'serie'"})
                return
        if genre:
            filter["genre"] = genre
        if min_rating:
            if 10 >= min_rating >= 1:
                filter["rating"] = {"$gte": min_rating}
            else:
                self.set_status(400)
                self.write({"error": "Rating non compreso tra 1 e 10"})
                return

        studenti = await media_collection.find(filter).to_list()
        for studente in studenti:
            studente["_id"] = str(studente["_id"])

        self.write({"totale": len(studenti), "studenti": studenti})

    async def post(self):
        pass

    async def put(self):
        pass

    async def delete(self):
        pass

def make_app():
    return tornado.web.Application([
        (r"/media", MediaHandler),
        (r"/media/([0-9a-fA-F]{24})", MediaHandler)
    ])


async def main():
    app = make_app()
    app.listen(8888)
    print("Server avviato su http://localhost:8888/media")
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer arrestato.")
    except Exception as e:
        print(f"Errore critico: {e}")
