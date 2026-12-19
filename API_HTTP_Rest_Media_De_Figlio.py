import asyncio
from json import JSONDecodeError

import tornado.web
import tornado.escape
import json
from bson import ObjectId
from pymongo import AsyncMongoClient

client = AsyncMongoClient("mongodb://localhost:27017")
db = client["media_db"]
media_collection = db["media"]

class MediaHandler(tornado.web.RequestHandler):

    async def get(self, id=None):

        if id is not None:
            risultato= await media_collection.find_one({"_id": ObjectId(id)})
            if risultato:
                risultato["_id"] = str(risultato["_id"])
                self.write(risultato)
            else:
                self.set_status(404)
                self.write({"error": "Not found"})
            return

        filter = {}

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
            try:
                min_rating = int(min_rating)
                if 10 >= min_rating >= 1:
                    filter["rating"] = {"$gte": min_rating}
                else:
                    self.set_status(400)
                    self.write({"error": "Rating non compreso tra 1 e 10"})
                    return
            except ValueError:
                self.set_status(400)
                self.write({"error": "Il valore rating non è un'intero"})
                return

        studenti = await media_collection.find(filter).to_list()
        for studente in studenti:
            studente["_id"] = str(studente["_id"])

        self.write({"totale": len(studenti), "studenti": studenti})

    async def post(self):
        try:
            dati = json.loads(self.request.body)

            if "title" not in dati or "category" not in dati or "genre" not in dati or "rating" not in dati:
                self.set_status(400)
                self.write({"errore": "servono titolo, categoria e genere"})
                return

            if type(dati["rating"]) is not int:
                self.set_status(400)
                self.write({"errore": "rating deve essere un numero intero"})
                return

            if dati["category"] not in ["film", "serie"]:
                self.set_status(400)
                self.write({"errore": "categoria diversa da 'film' o 'serie'"})
                return

            risultato = await media_collection.insert_one(dati)
            dati["_id"] = str(risultato.inserted_id)

            self.set_status(201)
            self.set_header("Location", "/media/" + dati["_id"])
            self.write(dati)

        except JSONDecodeError:
            self.set_status(400)
            self.write({"errore": "json malformato"})
            return

    async def put(self, id):
        try:
            dati = json.loads(self.request.body)

            risultato = await media_collection.update_one({"_id": ObjectId(id)}, {"$set": dati})
            if risultato.matched_count != 0:
                self.set_status(202)
            else:
                self.set_status(404)
                self.write({"error": "risorsa non trovata"})

        except JSONDecodeError:
            self.set_status(400)
            self.write({"errore": "json malformato"})
            return

    async def delete(self, id):
        risultato = await media_collection.delete_one({"_id": ObjectId(id)})
        if risultato.deleted_count != 0:
            self.set_status(204)
        else:
            self.set_status(404)
            self.write({"error": "risorsa non trovata"})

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
