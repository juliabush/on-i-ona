#!/usr/bin/env python3
"""Generate menu HTML and translation JSON."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def item(key, pl_name, pl_price, pl_desc, en_name, en_price, en_desc):
    return {
        "key": key,
        "pl": {"name": pl_name, "price": pl_price, "desc": pl_desc},
        "en": {"name": en_name, "price": en_price, "desc": en_desc},
    }


def item_html(it):
    k = it["key"]
    pl = it["pl"]
    price = (
        f'\n                    <span class="menu-item-price" data-i18n="menu.{k}.price">{pl["price"]}</span>'
        if pl["price"]
        else ""
    )
    desc = (
        f'\n                  <p class="menu-item-desc" data-i18n="menu.{k}.desc">{pl["desc"]}</p>'
        if pl.get("desc")
        else ""
    )
    return f"""                <li class="menu-item">
                  <motion class="menu-item-head">
                    <span class="menu-item-name" data-i18n="menu.{k}.name">{pl["name"]}</span>{price}
                  </div>{desc}
                </li>""".replace("<motion ", "<div ").replace("</motion>", "</div>")


def sub(i18n, text):
    return f'              <h4 class="menu-subcategory-heading" data-i18n="{i18n}">{text}</h4>\n'


BREAKFAST = [
    item("breakfast.jezyckie", "JEŻYCKIE ŚNIADANIE", "39 zł", "jajecznica (na maśle / z boczkiem / z pomidorami), twaróg, żółty ser, sałatka, pieczywo, masło", "JEŻYCKIE ŚNIADANIE", "39 PLN", "scrambled eggs (with butter / bacon / tomatoes), cottage cheese, yellow cheese, salad, bread, butter"),
    item("breakfast.english", "ŚNIADANIE ANGIELSKIE", "44 zł", "jajka sadzone, parówki, boczek, fasolka po bretońsku, boczniaki, grillowany pomidor, pieczywo, masło", "ENGLISH BREAKFAST", "44 PLN", "fried eggs, frankfurters, bacon, baked beans, oyster mushrooms, grilled tomato, bread, butter"),
    item("breakfast.toast", "TOST JEŻYCKI", "42 zł", "chleb, kapusta kiszona, sos jeżycki, cheddar, boczek lub szynka", "TOST JEŻYCKI", "42 PLN", "bread, sauerkraut, sos jeżycki, cheddar, bacon or ham"),
    item("breakfast.schiacciata_mushroom", "SCHIACCIATA Z BOCZNIAKAMI", "47 zł", "ciabatta, szarpane boczniaki, chutney z czerwonej cebuli, sałata, ogórki, musztardowe mayo", "SCHIACCIATA WITH OYSTER MUSHROOMS", "47 PLN", "ciabatta, pulled oyster mushrooms, red onion chutney, lettuce, pickles, mustard mayo"),
    item("breakfast.schiacciata_pork", "SCHIACCIATA Z PULLED PORK", "44 zł", "ciabatta, pulled pork, boczek, chutney cebulowy, sałata, ogórki, musztardowe mayo", "SCHIACCIATA WITH PULLED PORK", "44 PLN", "ciabatta, pulled pork, bacon, onion chutney, lettuce, pickles, mustard mayo"),
    item("breakfast.shakshuka", "SZAKSZUKA Z FETĄ", "39 zł", "jajka, sos pomidorowo-paprykowy z czosnkiem i kminkiem, feta, sałata, pieczywo, masło", "SHAKSHUKA WITH FETA", "39 PLN", "eggs, tomato and pepper sauce with garlic and cumin, feta, lettuce, bread, butter"),
    item("breakfast.pulled_omelette", "OMLET Z PULLED PORK", "44 zł", "omlet z 3 jajek, pulled pork, sałata, ogórki, pieczywo, masło", "PULLED PORK OMELETTE", "44 PLN", "3-egg omelette, pulled pork, lettuce, pickles, bread, butter"),
    item("breakfast.sweet_omelette", "SŁODKI OMLET Z OWOCAMI", "37 zł", "omlet z 3 jajek, jogurt, świeże owoce, puree owocowe", "SWEET OMELETTE WITH FRUIT", "37 PLN", "3-egg omelette, yogurt, fresh fruit, fruit puree"),
    item("breakfast.oatmeal", "OWSIANKA", "28 zł", "owsianka, świeże owoce, jogurt naturalny, dodatek (puree owocowe / miód)\nMasło orzechowe (łyżka) – 5 zł · Białko (30 g) – 9 zł", "OATMEAL", "28 PLN", "oatmeal, fresh fruit, natural yogurt, extra icing (fruit puree / honey)\nPeanut butter (tablespoon) – 5 PLN · Protein supplement (30 g) – 9 PLN"),
    item("breakfast.sides", "Dodatki", "", "chleb (bezglutenowy) – 6 zł · potrójny boczek – 6 zł · parówka – 6 zł · twaróg – 7 zł · awokado – 9 zł · jajko – 3 zł · musztarda/ketchup – 3 zł", "Sides", "", "bread (gluten-free) – 6 PLN · triple bacon – 6 PLN · sausage – 6 PLN · cottage cheese – 7 PLN · avocado – 9 PLN · egg – 3 PLN · mustard/ketchup – 3 PLN"),
]

LUNCH = [
    item("lunch.spring_soup", "WIOSENNA ZUPA WARZYWNA", "24 zł", "młode warzywa, lekki wywar warzywny", "SPRING VEGETABLE SOUP", "24 PLN", "young vegetables, light vegetable broth"),
    item("lunch.pork_cutlet", "KOTLET SCHABOWY", "44 zł", "klasyczny kotlet schabowy, ziemniaki, buraczki", "PORK CUTLET", "44 PLN", "classic breaded pork cutlet, potatoes, beets"),
    item("lunch.veg_cutlet", "KOTLET WEGETARIAŃSKI", "42 zł", "panierowane boczniaki, ziemniaki, buraczki", "VEGETARIAN CUTLET", "42 PLN", "breaded oyster mushrooms, potatoes, beets"),
    item("lunch.pulled_pork", "PULLED PORK", "47 zł", "pulled pork, pieczone ziemniaki, ogórki, sałatka", "PULLED PORK", "47 PLN", "pulled pork, roasted potatoes, pickles, salad"),
    item("lunch.cauliflower", "KALAFIOR / KURCZAK PANIEROWANY Z KASZĄ I WARZYWAMI", "36 zł / 38 zł", "bulgur z warzywami, panierowany kalafior lub kurczak, marynowana czerwona cebula, sambal mayo, pietruszka", "BREADCRUMBED CAULIFLOWER / CHICKEN WITH GROATS AND VEGETABLES", "36 PLN / 38 PLN", "bulgur with vegetables, breaded cauliflower or chicken, pickled red onion, sambal mayo, parsley"),
    item("lunch.pasta_chicken", "MAKARON Z CUKINIĄ I KURCZAKIEM", "44 zł", "sos z cukinii i brokułów, kurczak, czosnek, szpinak", "PASTA WITH ZUCCHINI AND CHICKEN", "44 PLN", "zucchini and broccoli sauce, chicken, garlic, spinach"),
    item("lunch.pasta_tomato", "MAKARON Z CUKINIĄ I SUSZONYMI POMIDORAMI", "38 zł", "sos z cukinii i brokułów, suszone pomidory, czosnek, szpinak", "PASTA WITH ZUCCHINI AND SUN-DRIED TOMATOES", "38 PLN", "zucchini and broccoli sauce, sun-dried tomatoes, garlic, spinach"),
    item("lunch.burger", "BURGER Z BOCZNIKAMI / KURCZAKIEM (PANKO)", "49 zł", "curry mayo, sałata lodowa, szalotka, chilli", "OYSTER MUSHROOM / CHICKEN BURGER (PANKO)", "49 PLN", "curry mayo, iceberg lettuce, shallots, chilli"),
    item("lunch.mini_burgers", "MINI BURGERY Z ZIEMNIAKAMI I SOSEM KOREAŃSKIM", "49 zł", "boczniak / stripsy z kurczaka / pulled pork — wieprzowina, musztardowe mayo, sałata, ogórki", "MINI BURGERS WITH POTATOES AND KOREAN SAUCE", "49 PLN", "oyster mushroom / chicken strips / pulled pork — pork, mustard mayo, lettuce, pickles"),
    item("lunch.sides", "Dodatki", "", "ziemniaki pieczone – 12 zł · pulled pork – 18 zł · sosy (60 ml) – 5 zł", "Sides", "", "baked potatoes – 12 PLN · pulled pork – 18 PLN · sauces (60 ml) – 5 PLN"),
    item("lunch.cheese_board", "DESKA SERÓW I WĘDLIN", "65 zł", "wybór serów i wędlin, oliwa, oliwki, pieczywo", "CHEESE & COLD CUTS BOARD", "65 PLN", "selection of cheeses and cold cuts, olive oil, olives, bread"),
    item("lunch.nachos", "NACHOS", "15 zł / 30 zł", "standard / duża porcja", "NACHOS", "15 PLN / 30 PLN", "standard / large"),
]

COFFEE = [
    item("coffee.espresso", "Espresso", "10 zł", None, "Espresso", "10 PLN", None),
    item("coffee.doppio", "Espresso doppio", "12 zł", None, "Espresso doppio", "12 PLN", None),
    item("coffee.macchiato", "Espresso macchiato", "12 zł", None, "Espresso macchiato", "12 PLN", None),
    item("coffee.tonic", "Tonic espresso (250 ml)", "18 zł", None, "Tonic espresso (250 ml)", "18 PLN", None),
    item("coffee.orange", "Orange espresso (250 ml)", "19 zł", None, "Orange espresso (250 ml)", "19 PLN", None),
    item("coffee.barraquito", "Barraquito (250 ml)", "26 zł", None, "Barraquito (250 ml)", "26 PLN", None),
    item("coffee.americano", "Double americano (250 ml)", "14 zł", None, "Double americano (250 ml)", "14 PLN", None),
    item("coffee.flatwhite", "Flat white", "", "małe 250 ml – 17 zł · duże 400 ml – 21 zł", "Flat white", "", "small 250 ml – 17 PLN · large 400 ml – 21 PLN"),
    item("coffee.cappuccino", "Cappuccino", "", "małe 250 ml – 14 zł · duże 400 ml – 17 zł", "Cappuccino", "", "small 250 ml – 14 PLN · large 400 ml – 17 PLN"),
    item("coffee.latte", "Latte (300 ml)", "15 zł", None, "Latte (300 ml)", "15 PLN", None),
    item("coffee.iced", "Kawa mrożona (400 ml)", "19 zł", None, "Iced coffee (400 ml)", "19 PLN", None),
]

TEA = [
    item("tea.selection", "Herbata", "14 zł", "czarna, zielona, biała, jaśminowa, mango-granat, owoce jagodowe, szarlotka, rooibos pomarańczowy, truskawkowa, mięta, mięta-mango", "Tea", "14 PLN", "black, green, white, jasmine, mango-pomegranate, forest fruits, apple pie, orange rooibos, strawberry, mint, mint-mango"),
    item("tea.iced", "Herbata mrożona", "20 zł", "jaśminowa, mango-granat, owoce jagodowe, szarlotka, rooibos pomarańczowy, truskawkowa, mięta, mięta-mango", "Iced tea", "20 PLN", "jasmine, mango-pomegranate, forest fruits, apple pie, orange rooibos, strawberry, mint, mint-mango"),
    item("tea.turmeric", "Herbata z kurkumą", "19 zł", "herbata, kurkuma, cytryna, imbir, miód", "Turmeric tea", "19 PLN", "tea, turmeric, lemon, ginger, honey"),
    item("tea.raspberry", "Herbata z malinami", "19 zł", "herbata, cytryna, miód, cynamon, puree malinowe", "Raspberry tea", "19 PLN", "tea, lemon, honey, cinnamon, raspberry purée"),
    item("infusion.her", "Napar „Jej”", "19 zł", "kurkuma, cynamon, goździki, suszone owoce, syrop z kwiatów bzu, limonka", "„Her” infusion", "19 PLN", "turmeric, cinnamon, cloves, dried fruit, elderflower syrup, lime"),
    item("infusion.his", "Napar „Jego”", "19 zł", "imbir, miód, rozmaryn, sok z cytryny, pomarańcza, cytryna", "„His” infusion", "19 PLN", "ginger, honey, rosemary, lemon juice, orange, lemon"),
    item("infusion.raspberry", "Napar malinowy", "19 zł", "puree malinowe, kardamon, rozmaryn, pomarańcza, miód", "Raspberry infusion", "19 PLN", "raspberry purée, cardamom, rosemary, orange, honey"),
    item("infusion.tamarind", "Napar z tamaryndowca i chili", "19 zł", "wyciąg z tamaryndowca, imbir, limonka, chili, pomarańcza, miód", "Tamarind & chilli infusion", "19 PLN", "tamarind extract, ginger, lime, chilli, orange, honey"),
    item("drinks.hot_chocolate", "Gorąca czekolada z bitą śmietaną", "19 zł", "czekolada, pianki marshmallow", "Hot chocolate with whipped cream", "19 PLN", "chocolate, marshmallows"),
    item("drinks.milk_swap", "Zamień mleko", "", "bez laktozy lub roślinne: soja, migdał, kokos, owies – 3 zł · spienione mleko – 1 zł", "Milk swap", "", "lactose-free or plant: soy, almond, coconut, oat – 3 PLN · extra foam – 1 PLN"),
]

COLD = [
    item("cold.perlage_300", "Woda perlage 300 ml", "10 zł", None, "Sparkling water 300 ml", "10 PLN", None),
    item("cold.perlage_700", "Woda perlage 700 ml", "17 zł", None, "Sparkling water 700 ml", "17 PLN", None),
    item("cold.water_300", "Woda (niegazowana / gazowana) 300 ml", "8 zł", None, "Water (still / sparkling) 300 ml", "8 PLN", None),
    item("cold.water_700", "Woda (niegazowana / gazowana) 700 ml", "13 zł", None, "Water (still / sparkling) 700 ml", "13 PLN", None),
    item("cold.coconut", "Woda kokosowa 330 ml", "16 zł", None, "Coconut water 330 ml", "16 PLN", None),
    item("cold.lemonade", "Lemoniada 400 ml", "20 zł", "ogórkowo-bazyliowa, zielona herbata, marakuja, kwiat bzu, cytrynowa, lychee, rabarbar, malina, mango, yuzu", "Lemonade 400 ml", "20 PLN", "cucumber-basil, green tea, passion fruit, elderflower, lemon, lychee, rhubarb, raspberry, mango, yuzu"),
    item("cold.juice_fresh", "Sok świeżo wyciskany 250 ml", "20 zł", None, "Freshly squeezed juice 250 ml", "20 PLN", None),
    item("cold.juice", "Sok owocowy 330 ml", "12 zł", "jabłko, pomarańcza", "Fruit juice 330 ml", "12 PLN", "apple, orange"),
    item("cold.on_lemon", "On Lemon", "15 zł", None, "On Lemon", "15 PLN", None),
    item("cold.to_nic", "To Nic", "15 zł", None, "To Nic", "15 PLN", None),
]

MATCHA = [
    item("matcha.hot", "Matcha tradycyjna na ciepło", "17 zł", None, "Traditional hot matcha", "17 PLN", None),
    item("matcha.tonic", "Matcha tonic", "18 zł", None, "Matcha tonic", "18 PLN", None),
    item("matcha.iced", "Matcha mrożona", "26 zł", "mango, yuzu, ananas, żabikobaka, jagody, malina, marakuja", "Iced matcha", "26 PLN", "mango, yuzu, pineapple, passion fruit, berries, raspberry"),
    item("matcha.lemonade_bb", "Lemoniada matcha borówka–kokos", "24 zł", "matcha, woda kokosowa, puree borówkowe", "Matcha lemonade blueberry–coconut", "24 PLN", "matcha, coconut water, blueberry purée"),
    item("matcha.lemonade_honey", "Miód–limonka", "19 zł", "matcha, woda, sok z limonki, miód", "Honey–lime", "19 PLN", "matcha, water, lime juice, honey"),
    item("matcha.lemonade_orange", "Pomarańcza", "19 zł", "matcha, świeży sok pomarańczowy", "Orange", "19 PLN", "matcha, fresh orange juice"),
]

BEER = [
    item("beer.za_miastem", "Browar Za Miastem 0,5 l", "20 zł", "zajrzyj do lodówki i wybierz swój smak", "Browar Za Miastem 0.5 l", "20 PLN", "check the fridge and pick your flavour"),
    item("beer.czech", "Piwo czeskie 0,5 l", "20 zł", None, "Czech beer 0.5 l", "20 PLN", None),
    item("beer.cieszyn", "Cieszyn Lager 0,33 l", "16 zł", None, "Cieszyn Lager 0.33 l", "16 PLN", None),
]

META_PL = {
    "eyebrow": "Śniadanie · lunch · napoje",
    "title": "Menu",
    "lead": "Śniadanie i lunch serwowane cały dzień.",
    "catAllDay": "ŚNIADANIE I LUNCH CAŁY DZIEŃ",
    "catBreakfast": "ŚNIADANIE",
    "catLunch": "LUNCH",
    "catDrinks": "NAPOJE CIEPŁE I ZIMNE",
    "catCoffee": "KAWA",
    "catTea": "HERBATA",
    "catCold": "NA ZIMNO",
    "catMatcha": "MATCHA",
    "catBeer": "PIWO I KRAFTY",
    "serviceNote": "Śniadanie i lunch serwujemy przez cały dzień — zapytaj o aktualną kartę u obsługi.",
}

META_EN = {
    "eyebrow": "Breakfast · lunch · drinks",
    "title": "Menu",
    "lead": "Breakfast and lunch served all day.",
    "catAllDay": "BREAKFAST AND LUNCH ALL DAY",
    "catBreakfast": "BREAKFAST",
    "catLunch": "LUNCH",
    "catDrinks": "HOT & COLD DRINKS",
    "catCoffee": "COFFEE",
    "catTea": "TEA",
    "catCold": "COLD DRINKS",
    "catMatcha": "MATCHA",
    "catBeer": "BEER & CRAFT",
    "serviceNote": "Breakfast and lunch are served all day — ask our team about the current menu.",
}


def render_list(items):
    return "\n".join(item_html(i) for i in items)


def render_drink_category(cat_key, pl_title, items):
    return f"""{sub(f"menu.{cat_key}", pl_title)}
              <ul class="menu-items">
{render_list(items)}
              </ul>
"""


def nest(menu, key, pl_entry, en_entry):
    parts = key.split(".")
    c = menu
    for p in parts[:-1]:
        c = c.setdefault(p, {})
    c[parts[-1]] = pl_entry


def build_menu_json(meta, all_items, lang):
    menu = dict(meta)
    for it in all_items:
        src = it[lang]
        entry = {"name": src["name"], "price": src["price"] or ""}
        if src.get("desc"):
            entry["desc"] = src["desc"]
        nest(menu, it["key"], entry, entry) if lang == "pl" else None
    # fix: nest separately per lang
    return menu


def build_menu_json_for_lang(meta, all_items, lang):
    menu = dict(meta)
    for it in all_items:
        src = it[lang]
        entry = {"name": src["name"], "price": src["price"] or ""}
        if src.get("desc"):
            entry["desc"] = src["desc"]
        parts = it["key"].split(".")
        cur = menu
        for p in parts[:-1]:
            cur = cur.setdefault(p, {})
        cur[parts[-1]] = entry
    return menu


def main():
    all_items = BREAKFAST + LUNCH + COFFEE + TEA + COLD + MATCHA + BEER

    food_html = f"""            <div class="menu-category">
              <h3 class="menu-category-heading" data-i18n="menu.catAllDay">ŚNIADANIE I LUNCH CAŁY DZIEŃ</h3>
{sub("menu.catBreakfast", "ŚNIADANIE")}
              <ul class="menu-items">
{render_list(BREAKFAST)}
              </ul>
{sub("menu.catLunch", "LUNCH")}
              <ul class="menu-items">
{render_list(LUNCH)}
              </ul>
            </div>"""

    drinks_html = f"""            <div class="menu-category">
              <h3 class="menu-category-heading" data-i18n="menu.catDrinks">NAPOJE CIEPŁE I ZIMNE</h3>
{render_drink_category("catCoffee", "KAWA", COFFEE)}
{render_drink_category("catTea", "HERBATA", TEA)}
{render_drink_category("catCold", "NA ZIMNO", COLD)}
{render_drink_category("catMatcha", "MATCHA", MATCHA)}
{render_drink_category("catBeer", "PIWO I KRAFTY", BEER)}
            </div>"""

    catalog = f"""          <div class="menu-catalog">
            <div class="menu-catalog-columns">
              <div class="menu-catalog-col menu-catalog-col--food">
{food_html}
              </div>
              <div class="menu-catalog-col menu-catalog-col--drinks">
{drinks_html}
              </div>
            </div>

            <p class="menu-note" data-i18n="menu.serviceNote">
              Śniadanie i lunch serwujemy przez cały dzień — zapytaj o aktualną kartę u obsługi.
            </p>
          </div>"""

    index = (ROOT / "index.html").read_text()
    new_index = re.sub(
        r'          <div class="menu-catalog">[\s\S]*?<p class="menu-note"[^>]*>[\s\S]*?</p>\s*</motion>\s*</motion>',
        catalog + "\n        </div>",
        index,
        count=1,
    )
    if new_index == index:
        new_index = re.sub(
            r'          <motion class="menu-catalog">[\s\S]*?<p class="menu-note"[^>]*>[\s\S]*?</p>\s*</motion>',
            catalog,
            index,
            count=1,
        )
    new_index = new_index.replace("motion", "div") if "menu-catalog" not in new_index else new_index

    new_index = re.sub(
        r'          <div class="menu-catalog">[\s\S]*?<p class="menu-note" data-i18n="menu.serviceNote">[\s\S]*?</p>\s*</div>',
        catalog,
        (ROOT / "index.html").read_text(),
        count=1,
    )

    new_index = new_index.replace(
        'data-i18n="menu.eyebrow">Śniadania · kawa · sezonowo',
        'data-i18n="menu.eyebrow">Śniadanie · lunch · napoje',
    ).replace(
        "Śniadania serwowane codziennie do 14:00 — potem słodkie i kawa.",
        "Śniadanie i lunch serwowane cały dzień.",
    )

    (ROOT / "index.html").write_text(new_index)

    for lang, meta in [("pl", META_PL), ("en", META_EN)]:
        path = ROOT / "translations" / f"{lang}.json"
        data = json.loads(path.read_text())
        data["menu"] = build_menu_json_for_lang(meta, all_items, lang)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")

    print("OK:", len(all_items), "items")


if __name__ == "__main__":
    main()
