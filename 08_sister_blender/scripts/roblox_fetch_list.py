# Items fetched for "Follow The Little Light" (all made by Roblox, official catalog)
SHIRTS = {144076358: "Blue and Black Motorcycle Shirt", 398633584: "Denim Jacket with White Hoodie",
          273377471: "Neon Blue Animal Hoodie", 382538295: "Guitar Tee with Black Jacket", 607785314: "ROBLOX Jacket",
          14815761: "Black and Red", 382538059: "Green Jersey", 382537702: "Teal Shirt",
          398634295: "Pastel Starburst Top with Gray Jacket", 398635081: "Blue Plaid Shirt",
          144076436: "Grey Striped Shirt with Denim Jacket", 3670737444: "Roblox Shirt - Simple Pattern"}
PANTS = {398633812: "Black Jeans with White Shoes", 382538503: "Black Jeans with Sneakers", 382537569: "Black Jeans",
         129458426: "Jeans", 144076760: "Dark Green Jeans", 398634487: "Beautiful You Jeans",
         382537950: "Jean Shorts with White Shoes"}
HAIR = {376548738: "Brown Charmer Hair", 376524487: "Blonde Spiked Hair", 62234425: "Brown Hair", 13745548: "Cinnamon Hair",
        2956239660: "Belle Of Belfast Long Red Hair", 1103003368: "Orange Beanie with Black Hair",
        398672920: "Black Manga Hero Hair", 376526888: "Straight Blonde Hair", 16630147: "Beautiful Hair for Beautiful People",
        295456068: "Dreamy Black Hair", 63690008: "Pal Hair"}


def fetch_all(budget=60):
    import time, json, os
    t0 = time.time(); log = {}
    for d, fn in ((SHIRTS, rb.clothing_template), (PANTS, rb.clothing_template), (HAIR, rb.accessory)):
        for i, n in d.items():
            if time.time() - t0 > budget: return log, False
            try:
                rb.thumb(i); r = fn(i); log[i] = "ok"
            except Exception as e:
                log[i] = "ERR " + str(e)[:80]
            time.sleep(0.6)
    return log, True
