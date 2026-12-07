from django.db import migrations


METRO_CEBU_ZONES = {
    "Carcar City": [
        "Bolinawan", "Buenavista", "Calidngan", "Can-asujan", "Guadalupe",
        "Liburon", "Napo", "Ocana", "Perrelos", "Poblacion I",
        "Poblacion II", "Poblacion III", "Tuyom", "Valencia", "Valladolid",
    ],
    "Cebu City": [
        "Adlaon", "Agsungot", "Apas", "Babag", "Bacayan", "Banilad",
        "Basak Pardo", "Basak San Nicolas", "Binaliw", "Bonbon", "Budlaan",
        "Buhisan", "Bulacao", "Buot", "Busay", "Calamba", "Cambinocot",
        "Camputhaw", "Capitol Site", "Carreta", "Cogon Pardo", "Cogon Ramos",
        "Day-as", "Duljo Fatima", "Ermita", "Guadalupe", "Guba",
        "Hipodromo", "Inayawan", "Kalubihan", "Kalunasan", "Kamagayan",
        "Kasambagan", "Kinasang-an Pardo", "Labangon", "Lahug",
        "Lorega San Miguel", "Lusaran", "Luz", "Mabini", "Mabolo",
        "Malubog", "Mambaling", "Pahina Central", "Pahina San Nicolas",
        "Pamutan", "Pardo", "Pari-an", "Paril", "Pasil", "Pit-os",
        "Poblacion Pardo", "Pulangbato", "Pung-ol Sibugay", "Punta Princesa",
        "Quiot Pardo", "Sambag I", "Sambag II", "San Antonio", "San Jose",
        "San Nicolas Proper", "San Roque", "Santa Cruz", "Santo Nino",
        "Sapangdaku", "Sawang Calero", "Sinsin", "Sirao", "Suba",
        "Sudlon I", "Sudlon II", "T. Padilla", "Tabunan", "Tagba-o",
        "Talamban", "Taptap", "Tejero", "Tinago", "Tisa", "To-ong", "Zapatera",
    ],
    "Compostela": [
        "Bagalnga", "Basak", "Buluang", "Cabadiangan", "Cambayog",
        "Canamucan", "Cogon", "Dapdap", "Estaca", "Lupa", "Magay",
        "Mulao", "Panangban", "Poblacion", "Tag-ube", "Tamiao", "Tubigan",
    ],
    "Consolacion": [
        "Cabangahan", "Cansaga", "Casili", "Danglag", "Garing", "Jugan",
        "Lamac", "Lanipga", "Nangka", "Panas", "Panoypoy", "Pitogo",
        "Poblacion Occidental", "Poblacion Oriental", "Polog", "Pulpogan",
        "Sacsac", "Tayud", "Tilhaong", "Tolotolo", "Tugbongan",
    ],
    "Cordova": [
        "Alegria", "Bangbang", "Buagsong", "Catarman", "Cogon", "Dapitan",
        "Day-as", "Gabi", "Gilutongan", "Ibabao", "Pilipog", "Poblacion",
        "San Miguel",
    ],
    "Danao City": [
        "Baliang", "Bayabas", "Binaliw", "Cabungahan", "Cagat-Lamac",
        "Cahumayan", "Cambanay", "Cambubho", "Cogon-Cruz", "Danasan",
        "Dungga", "Dunggoan", "Guinacot", "Guinsay", "Ibo", "Langosig",
        "Lawaan", "Licos", "Looc", "Magtagobtob", "Malapoc", "Manlayag",
        "Mantija", "Masaba", "Maslog", "Nangka", "Oguis", "Pili",
        "Poblacion", "Quisol", "Sabang", "Sacsac", "Sandayong Norte",
        "Sandayong Sur", "Santa Rosa", "Santican", "Sibacan", "Suba",
        "Taboc", "Taytay", "Togonon", "Tuburan Sur",
    ],
    "Lapu-Lapu City": [
        "Agus", "Babag", "Bankal", "Baring", "Basak", "Buaya", "Calawisan",
        "Canjulao", "Caw-oy", "Cawhagan", "Caubian", "Gun-ob", "Ibo",
        "Looc", "Mactan", "Maribago", "Marigondon", "Pajac", "Pajo",
        "Pangan-an", "Poblacion", "Punta Engano", "Pusok", "Sabang",
        "San Vicente", "Santa Rosa", "Subabasbas", "Talima", "Tingo",
        "Tungasan",
    ],
    "Liloan": [
        "Cabadiangan", "Calero", "Catarman", "Cotcot", "Jubay", "Lataban",
        "Mulao", "Poblacion", "San Roque", "San Vicente", "Santa Cruz",
        "Tabla", "Tayud", "Yati",
    ],
    "Mandaue City": [
        "Alang-alang", "Bakilid", "Banilad", "Basak", "Cabancalan",
        "Cambaro", "Canduman", "Casili", "Casuntingan", "Centro",
        "Cubacub", "Guizo", "Ibabao-Estancia", "Jagobiao", "Labogon",
        "Looc", "Maguikay", "Mantuyong", "Opao", "Pagsabungan", "Paknaan",
        "Subangdaku", "Tabok", "Tawason", "Tingub", "Tipolo", "Umapad",
    ],
    "Minglanilla": [
        "Cadulawan", "Calajo-an", "Camp 7", "Camp 8", "Cuanos", "Guindaruhan",
        "Linao", "Manduang", "Pakigne", "Poblacion Ward I",
        "Poblacion Ward II", "Poblacion Ward III", "Poblacion Ward IV",
        "Tubod", "Tulay", "Tunghaan", "Tungkil", "Tungkop", "Vito",
    ],
    "Naga City": [
        "Alpaco", "Bairan", "Balirong", "Cabungahan", "Cantao-an",
        "Central Poblacion", "Cogon", "Colon", "East Poblacion", "Inayagan",
        "Inoburan", "Jaguimit", "Lanas", "Langtad", "Lutac", "Mainit",
        "Mayana", "Naalad", "North Poblacion", "Pangdan", "Patag",
        "South Poblacion", "Tagjaguimit", "Tangke", "Tinaan", "Tuyan",
        "Uling", "West Poblacion",
    ],
    "San Fernando": [
        "Balud", "Balungag", "Basak", "Bugho", "Cabatbatan", "Greenhills",
        "Ilaya", "Lantawan", "Liburon", "Magsico", "Panadtaran",
        "Pitalo", "Poblacion North", "Poblacion South", "San Isidro",
        "Sangat", "Tabionan", "Tananas", "Tinubdan", "Tonggo", "Tubod",
    ],
    "Talisay City": [
        "Biasong", "Bulacao", "Cadulawan", "Camp IV", "Cansojong",
        "Dumlog", "Jaclupan", "Lagtang", "Lawaan I", "Lawaan II",
        "Lawaan III", "Linao", "Maghaway", "Manipis", "Mohon", "Poblacion",
        "Pooc", "San Isidro", "San Roque", "Tabunok", "Tangke", "Tapul",
    ],
}


def seed_metro_cebu_zones(apps, schema_editor):
    Zone = apps.get_model("cases", "Zone")
    names = []
    for lgu, barangays in METRO_CEBU_ZONES.items():
        names.append(lgu)
        for barangay in barangays:
            names.append(f"{lgu} - {barangay}")
    Zone.objects.bulk_create(
        [Zone(zone_name=name) for name in names],
        ignore_conflicts=True,
    )


class Migration(migrations.Migration):
    dependencies = [
        ("cases", "0002_case_submission_key"),
    ]

    operations = [
        migrations.RunPython(seed_metro_cebu_zones, migrations.RunPython.noop),
    ]
