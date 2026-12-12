import asyncio
import tornado.web
import tornado.escape
import json
from bson import ObjectId
from pymongo import AsyncMongoClient

client = AsyncMongoClient("mongodb://localhost:27017")
db = client["media_db"]
media_collection = db["media"]

def validate_category(cat):
    if cat != "film" and cat != "serie":
        return False
    return True

def validate_min_rating(min_rating):
    try:
        min_rating = int(min_rating)
    except ValueError:
        return False
    if 1 <= min_rating <= 10:
        return True
    return False

class MediaHandler(tornado.web.RequestHandler):

    async def get(self, media_id=None):
        if media_id:
            pass
        else:
            filtri = {}
            title = self.get_query_argument("title", None)
            category = self.get_query_argument("category", None)
            genre = self.get_query_argument("genre", None)
            min_rating = self.get_query_argument("min_rating", None)
            if title:
                filtri["title"] = title
            if category:
                if not validate_category(category):
                    self.set_status(400)
                    self.write({"error": "Categoria diversa da 'film' o 'serie'"})
                    return
                filtri["category"] = category
            if genre:
                filtri["genre"] = genre
            if min_rating:
                if not validate_min_rating(min_rating):
                    self.set_status(400)
                    self.write({"error": "Valore minimo di rating non valido"})
                    return
                filtri["rating"] = {"$gte": int(min_rating)}

            cursor = media_collection.find(filtri, {"_id": 0})
            match = []
            async for document in cursor:
                match.append(document)
            self.write({"tot": len(match), "doc": match})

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
