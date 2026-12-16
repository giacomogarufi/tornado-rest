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

def validate_id(id):
    try:
        id = ObjectId(id)
    except:
        return False
    return id

class MediaHandler(tornado.web.RequestHandler):

    async def get(self, media_id=None):
        if media_id:
            media_id = validate_id(media_id)
            if not media_id:
                self.set_status(400)
                self.write({"error": "ID non valido"})
                return

            match = await media_collection.find_one({"_id": media_id})
            if not match:
                self.set_status(404)
                self.write({"error": "Media non trovato"})
                return
            match["_id"] = str(match["_id"])
            self.write({"media": match})
            return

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
            if not match:
                self.set_status(404)
                self.write({"error": "Media non trovato"})
                return
            self.write({"tot": len(match), "doc": match})

    async def post(self):
        try:
            dati = json.loads(self.request.body.decode("utf-8"))
        except json.decoder.JSONDecodeError:
            self.set_status(400)
            self.write({"errore": "Body formattato in modo errato"})
            return

        if "title" not in dati or "category" not in dati or "genre" not in dati or "rating" not in dati:
            self.set_status(400)
            self.write({"errore": "Body formattato in modo errato"})
            return
        if not validate_category(dati["category"]):
            self.set_status(400)
            self.write({"errore": "Categoria errata"})
            return
        if not validate_min_rating(dati["rating"]):
            self.set_status(400)
            self.write({"errore": "Rating non valido"})
            return

        risultato = await media_collection.insert_one(dati)
        if risultato.acknowledged:
            self.set_status(201)
            self.write({"success": risultato.acknowledged})
            return
        self.set_status(500)
        self.write({"errore": "errore interno del database"})

    async def put(self, media_id):
        try:
            dati = json.loads(self.request.body.decode("utf-8"))
        except json.decoder.JSONDecodeError:
            self.set_status(400)
            self.write({"errore": "Body formattato in modo errato"})
            return

        if "title" not in dati or "category" not in dati or "genre" not in dati or "rating" not in dati:
            self.set_status(400)
            self.write({"errore": "Body formattato in modo errato"})
            return
        if not validate_category(dati["category"]):
            self.set_status(400)
            self.write({"errore": "Categoria errata"})
            return
        if not validate_min_rating(dati["rating"]):
            self.set_status(400)
            self.write({"errore": "Rating non valido"})
            return
        media_id = validate_id(media_id)
        if not media_id:
            self.set_status(400)
            self.write({"errore": "ID non valido"})
            return

        r = await media_collection.update_one({"_id": media_id}, {"$set": dati})
        if r.matched_count != 0:
            self.set_status(201)
            self.write({"risultato": r.acknowledged})
            return
        else:
            self.set_status(404)
            self.write({"error": "Media non trovato"})
            return

    async def delete(self, media_id):
        media_id = validate_id(media_id)
        if not media_id:
            self.set_status(400)
            self.write({"errore": "ID non valido"})
            return

        r = await media_collection.delete_one({"_id": media_id})
        if r.deleted_count != 0:
            self.set_status(204)
            return
        else:
            self.set_status(404)
            self.write({"error": "Media non trovato"})
            return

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
