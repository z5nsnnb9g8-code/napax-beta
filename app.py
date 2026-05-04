from flask import Flask, render_template, jsonify, request
from datetime import datetime
import math
import random
from ai_engine import AI_ENGINE

app = Flask(__name__)

CITY_DATA = {
    "الرياض": {"lat": 24.7136, "lng": 46.6753, "base": 64, "routes": ["طريق الملك فهد", "طريق مكة", "الدائري الشمالي", "طريق التخصصي"], "alt": ["الدائري الشرقي", "طريق الأمير تركي", "طريق العروبة"], "events": [
        {"title": "Riyadh Season", "place": "بوليفارد سيتي", "time": "20:30", "crowd": 92, "impact": "ضغط مرتفع قبل الفعالية وبعدها", "reason": "توافد جماهيري ومواقف مكتظة", "url": "https://webook.com/en/explore"},
        {"title": "معرض تقني", "place": "واجهة الرياض", "time": "18:00", "crowd": 76, "impact": "ازدحام متوسط على الطرق المحيطة", "reason": "خروج متزامن من المعرض", "url": "https://www.visitsaudi.com/en/saudi-calendar"},
        {"title": "مباراة كبرى", "place": "الأول بارك", "time": "21:00", "crowd": 88, "impact": "ازدحام على طريق الملك سعود ومحيط الملعب", "reason": "كثافة جماهيرية عالية", "url": "https://webook.com/en"},
    ]},
    "جدة": {"lat": 21.4858, "lng": 39.1925, "base": 60, "routes": ["طريق المدينة", "طريق الملك عبدالعزيز", "طريق الحرمين", "شارع التحلية"], "alt": ["طريق الأمير سلطان", "طريق صاري", "طريق الأمير ماجد"], "events": [
        {"title": "Jeddah Events", "place": "واجهة جدة البحرية", "time": "20:00", "crowd": 89, "impact": "ازدحام مرتفع باتجاه الواجهة", "reason": "حضور جماهيري ومداخل محدودة", "url": "https://webook.com/en/explore"},
        {"title": "مباراة كبرى", "place": "مدينة الملك عبدالله الرياضية", "time": "21:00", "crowd": 91, "impact": "ضغط على طريق المدينة وطريق الحرمين", "reason": "دخول وخروج الجمهور في وقت متقارب", "url": "https://webook.com/en"},
        {"title": "معرض عائلي", "place": "مركز جدة للفعاليات", "time": "18:30", "crowd": 66, "impact": "ازدحام متوسط قرب مداخل المركز", "reason": "مواقف محدودة وتوافد متدرج", "url": "https://www.visitsaudi.com/en/saudi-calendar"},
    ]},
    "مكة المكرمة": {"lat": 21.3891, "lng": 39.8579, "base": 70, "routes": ["طريق المسجد الحرام", "طريق العزيزية", "الدائري الثالث", "طريق أم القرى"], "alt": ["الدائري الرابع", "طريق الحج", "طريق الملك فيصل"], "events": [
        {"title": "كثافة عمرات", "place": "المنطقة المركزية", "time": "19:30", "crowd": 94, "impact": "ازدحام مرتفع حول الحرم", "reason": "توافد الزوار بعد المغرب", "url": "https://www.visitsaudi.com/en/saudi-calendar"},
        {"title": "فعالية توعوية", "place": "مركز مكة للمعارض", "time": "17:00", "crowd": 58, "impact": "ازدحام منخفض إلى متوسط", "reason": "توافد محدود قرب المركز", "url": "https://webook.com/en/explore"},
    ]},
    "المدينة المنورة": {"lat": 24.5247, "lng": 39.5692, "base": 57, "routes": ["طريق الملك فيصل", "طريق قباء", "الدائري الثاني", "طريق المطار"], "alt": ["طريق السلام", "الدائري الثالث", "طريق الجامعات"], "events": [
        {"title": "زيارة موسمية", "place": "المنطقة المركزية", "time": "20:15", "crowd": 86, "impact": "ازدحام مرتفع قرب المنطقة المركزية", "reason": "توافد الزوار بعد الصلاة", "url": "https://www.visitsaudi.com/en/saudi-calendar"},
        {"title": "ملتقى ثقافي", "place": "مركز الملك سلمان", "time": "18:00", "crowd": 61, "impact": "ازدحام متوسط", "reason": "حركة حضور متدرجة", "url": "https://webook.com/en/explore"},
    ]},
    "الدمام": {"lat": 26.4207, "lng": 50.0888, "base": 54, "routes": ["طريق الملك فهد", "طريق الأمير محمد", "طريق الظهران", "طريق الخليج"], "alt": ["طريق أبو بكر", "طريق الملك سعود", "طريق الكورنيش"], "events": [
        {"title": "فعالية الواجهة البحرية", "place": "كورنيش الدمام", "time": "19:45", "crowd": 74, "impact": "ازدحام متوسط إلى مرتفع", "reason": "تجمع عائلي ومواقف محدودة", "url": "https://webook.com/en/explore"},
        {"title": "معرض أعمال", "place": "الظهران إكسبو", "time": "17:30", "crowd": 69, "impact": "ضغط متوسط على طريق الظهران", "reason": "خروج موظفين وزوار في وقت واحد", "url": "https://www.visitsaudi.com/en/saudi-calendar"},
    ]},
    "الخبر": {"lat": 26.2172, "lng": 50.1971, "base": 53, "routes": ["طريق الملك سلمان", "طريق الكورنيش", "طريق الأمير تركي", "طريق الظهران"], "alt": ["طريق الملك خالد", "طريق العزيزية", "طريق الأمير فيصل"], "events": [
        {"title": "فعالية بحرية", "place": "واجهة الخبر", "time": "20:00", "crowd": 78, "impact": "ازدحام متوسط قرب الكورنيش", "reason": "حضور عائلي ومواقف محدودة", "url": "https://webook.com/en/explore"},
    ]},
    "أبها": {"lat": 18.2465, "lng": 42.5117, "base": 48, "routes": ["طريق السودة", "طريق الملك فهد", "طريق أبها الخميس"], "alt": ["طريق الأمير سلطان", "طريق المحالة", "طريق المطار"], "events": [
        {"title": "فعالية سياحية", "place": "السودة", "time": "17:30", "crowd": 72, "impact": "ازدحام متوسط على الطرق الجبلية", "reason": "كثافة زوار ومحدودية المسارات", "url": "https://www.visitsaudi.com/en/saudi-calendar"},
    ]},
    "الطائف": {"lat": 21.4373, "lng": 40.5127, "base": 46, "routes": ["طريق الهدا", "طريق الشفا", "طريق المطار"], "alt": ["طريق السيل", "طريق الملك خالد", "طريق وادي وج"], "events": [
        {"title": "مهرجان الورد", "place": "منتزه الردف", "time": "18:30", "crowd": 77, "impact": "ازدحام متوسط إلى مرتفع", "reason": "توافد سياحي ومواقف محدودة", "url": "https://www.visitsaudi.com/en/saudi-calendar"},
    ]},
    "تبوك": {"lat": 28.3835, "lng": 36.5662, "base": 42, "routes": ["طريق الملك فهد", "طريق المدينة", "طريق ضباء"], "alt": ["طريق الأمير سلطان", "طريق عمر بن الخطاب", "الدائري"], "events": [
        {"title": "فعالية عائلية", "place": "منتزه الأمير فهد", "time": "19:00", "crowd": 55, "impact": "ازدحام منخفض إلى متوسط", "reason": "حركة محلية حول المنتزه", "url": "https://webook.com/en/explore"},
    ]},
    "حائل": {"lat": 27.5114, "lng": 41.7208, "base": 41, "routes": ["طريق الملك عبدالعزيز", "طريق المدينة", "طريق القصيم"], "alt": ["طريق الأمير سلطان", "الدائري", "طريق المطار"], "events": [
        {"title": "فعالية تراثية", "place": "وسط المدينة", "time": "18:00", "crowd": 59, "impact": "ازدحام متوسط", "reason": "إغلاق جزئي وتنظيم دخول", "url": "https://www.visitsaudi.com/en/saudi-calendar"},
    ]},
}

EMERGENCY_NUMBERS = [
    {"name": "الطوارئ الموحد", "number": "911", "type": "primary", "icon": "🆘"},
    {"name": "الإسعاف", "number": "997", "type": "medical", "icon": "🚑"},
    {"name": "المرور", "number": "993", "type": "traffic", "icon": "🚦"},
    {"name": "أمن الطرق", "number": "996", "type": "road", "icon": "🛣️"},
    {"name": "الدفاع المدني", "number": "998", "type": "rescue", "icon": "🧯"},
    {"name": "الشرطة", "number": "999", "type": "security", "icon": "🚓"},
    {"name": "نجم", "number": "920000560", "type": "accident", "icon": "⭐"},
]

SERVICES = [
    {"type": "hospital", "name": "مستشفى", "icon": "🏥"},
    {"type": "pharmacy", "name": "صيدلية", "icon": "💊"},
    {"type": "fuel", "name": "محطة وقود", "icon": "⛽"},
    {"type": "police", "name": "مركز شرطة", "icon": "🚓"},
    {"type": "civil_defense", "name": "دفاع مدني", "icon": "🧯"},
    {"type": "mechanic", "name": "ورشة سيارات", "icon": "🔧"},
    {"type": "parking", "name": "مواقف", "icon": "🅿️"},
    {"type": "mosque", "name": "مسجد", "icon": "🕌"},
]

LIVE_REPORTS = [
    {"type": "حادث مروري", "road": "طريق الملك فهد", "city": "الرياض", "time": "قبل 4 دقائق", "impact": "مرتفع", "note": "تباطؤ في المسار الأيمن"},
    {"type": "أعمال صيانة", "road": "طريق المدينة", "city": "جدة", "time": "قبل 9 دقائق", "impact": "متوسط", "note": "إغلاق مسار واحد"},
    {"type": "مرور إسعاف", "road": "طريق الحرمين", "city": "جدة", "time": "قبل دقيقتين", "impact": "تنبيه", "note": "إخلاء المسار الأيسر"},
]

MEDICS = [
    {"id": 1, "name": "أ. نورة الحربي", "role": "مسعفة طوارئ", "city": "جدة", "lat": 21.4936, "lng": 39.1868, "status": "متاح", "shift": "مناوبة الآن", "phone": "997", "rating": 4.9},
    {"id": 2, "name": "فهد العتيبي", "role": "فني إسعاف", "city": "جدة", "lat": 21.5072, "lng": 39.2159, "status": "متاح", "shift": "قريب من موقع البلاغ", "phone": "997", "rating": 4.8},
    {"id": 3, "name": "د. سارة القحطاني", "role": "طبيبة طوارئ", "city": "الرياض", "lat": 24.7219, "lng": 46.6744, "status": "متاح", "shift": "مناوبة الآن", "phone": "997", "rating": 5.0},
    {"id": 4, "name": "عبدالله الزهراني", "role": "مسعف ميداني", "city": "مكة المكرمة", "lat": 21.3951, "lng": 39.8489, "status": "متاح", "shift": "قريب من الحرم", "phone": "997", "rating": 4.7},
    {"id": 5, "name": "ريم المطيري", "role": "ممرضة طوارئ", "city": "المدينة المنورة", "lat": 24.4686, "lng": 39.6122, "status": "متاح", "shift": "قريبة من المنطقة المركزية", "phone": "997", "rating": 4.8},
]

MEDIC_VOLUNTEERS = []

MEDIC_NAME_POOL = [
    "أ. نورة الحربي", "فهد العتيبي", "د. سارة القحطاني", "عبدالله الزهراني", "ريم المطيري",
    "خالد الغامدي", "د. ليان الشهري", "محمد السلمي", "أمل المالكي", "راكان الحربي",
    "د. عبدالعزيز المطيري", "سلمان الزهراني", "جود القحطاني", "ناصر العبدلي", "هيا الدوسري",
    "تركي الشمري", "نواف القرني", "د. مريم الأنصاري", "عبدالمجيد الثقفي", "بيان الحربي"
]

MEDIC_ROLE_POOL = [
    "مسعف طوارئ", "فني إسعاف", "مسعف ميداني", "ممرضة طوارئ", "طبيب طوارئ", "مستجيب أول", "أخصائي عناية حرجة"
]

def live_medic_pool(city, center_lat, center_lng, refresh_token=None):
    """
    توليد قائمة مسعفين متغيرة عند كل تحديث لمحاكاة بيانات GPS مباشرة.
    في النسخة التشغيلية يمكن استبدال هذه الدالة بقاعدة بيانات حقيقية أو API من مركز الإسعاف.
    """
    seed_value = str(refresh_token or datetime.now().strftime('%Y%m%d%H%M')) + city
    rng = random.Random(seed_value)
    names = MEDIC_NAME_POOL[:]
    rng.shuffle(names)
    generated = []
    for idx, name in enumerate(names[:7], start=101):
        # توزيع قريب حول مركز المدينة/موقع البلاغ ليظهر كأنه تتبع حي للمسعفين
        lat_offset = rng.uniform(-0.035, 0.035)
        lng_offset = rng.uniform(-0.035, 0.035)
        generated.append({
            "id": idx,
            "name": name,
            "role": rng.choice(MEDIC_ROLE_POOL),
            "city": city,
            "lat": center_lat + lat_offset,
            "lng": center_lng + lng_offset,
            "status": rng.choice(["متاح", "متاح", "متاح", "في الطريق"]),
            "shift": rng.choice(["مناوبة الآن", "قريب من موقع البلاغ", "ضمن نطاق الاستجابة", "جاهز للاستجابة"]),
            "phone": "997",
            "rating": round(rng.uniform(4.6, 5.0), 1),
        })
    return generated

def haversine_km(lat1, lng1, lat2, lng2):
    radius = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * radius * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def medic_eta(distance_km, urgency='حادث مروري'):
    base_speed = 55 if urgency in ['حادث مروري', 'حالة طارئة', 'مرور إسعاف'] else 42
    minutes = max(3, round((distance_km / base_speed) * 60 + random.randint(1, 4)))
    return f"{minutes} دقيقة"


def city_key():
    city = request.args.get("city") or "جدة"
    return city if city in CITY_DATA else "جدة"


def predict_score(city=None, hour=None, event_factor=None, incident_factor=None, report_type=None):
    city = city or city_key()
    info = CITY_DATA.get(city, CITY_DATA["جدة"])
    now = datetime.now()
    hour = now.hour if hour is None else int(hour)

    event_pressure = max([e["crowd"] for e in info["events"]], default=50)
    if event_factor is not None:
        event_pressure = max(20, min(100, int(event_factor)))
    city_reports = [r for r in LIVE_REPORTS if r.get("city") == city]
    reports_count = len(city_reports)
    active_report = report_type or (city_reports[0]["type"] if city_reports else "")
    network_quality = 96 if request.args.get("network") == "5g" else 90

    ai = AI_ENGINE.predict(
        city=city,
        hour=hour,
        event_pressure=event_pressure,
        report_type=active_report,
        reports_count=reports_count,
        weather=request.args.get("weather", "صحو"),
        network_quality=network_quality,
    )

    route = random.choice(info["routes"])
    alt = random.choice(info["alt"])
    save = random.randint(10, 28) if ai.score >= 55 else random.randint(3, 10)

    return {
        "city": city,
        "score": ai.score,
        "level": ai.level,
        "color": ai.color,
        "reason": ai.reason,
        "hour": hour,
        "current_route": route,
        "alternative_route": alt,
        "time_saved": f"{save} دقيقة",
        "distance": f"{random.randint(7, 22)}.{random.randint(1, 9)} كم",
        "route_code": f"NBX-AI-{random.randint(10,99)}",
        "advice": ai.advice,
        "confidence": ai.confidence,
        "model": ai.model_name,
        "model_accuracy": ai.model_accuracy,
        "top_factors": ai.top_factors,
        "message": f"توقع الذكاء الاصطناعي في {city}: ازدحام {ai.level} بنسبة {ai.score}% بسبب {ai.reason}.",
    }
@app.route('/')
def login():
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    return render_template('index.html')




@app.route('/health')
def health():
    return jsonify({
        "ok": True,
        "service": "NAPAx Beta Backend",
        "status": "running",
        "version": "beta-v1.1",
        "time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    })


@app.route('/api/beta-status')
def beta_status():
    city = city_key()
    p = predict_score(city)
    return jsonify({
        "release": "NAPAx Beta v1.1",
        "mode": "تجريبي قابل للعرض",
        "backend": "Flask API",
        "hosting_ready": True,
        "render_ready": True,
        "city": city,
        "live_modules": ["traffic_prediction", "live_map", "ambulance_alert", "nearest_medic", "events", "reports"],
        "current_prediction": p,
        "note": "هذه النسخة تستخدم بيانات تجريبية ومحاكاة ذكية قابلة للاستبدال بمصادر رسمية لاحقًا.",
    })

@app.route('/api/cities')
def cities():
    return jsonify([{"name": k, "lat": v["lat"], "lng": v["lng"]} for k, v in CITY_DATA.items()])


@app.route('/api/prediction')
def prediction():
    return jsonify(predict_score(city_key(), report_type=request.args.get("report")))


@app.route('/api/ai-model')
def ai_model():
    return jsonify(AI_ENGINE.info())

@app.route('/api/live-map')
def live_map():
    city = city_key()
    info = CITY_DATA[city]
    p = predict_score(city)
    cars = []
    density = 14 + int(p["score"] / 5)
    for i in range(density):
        cars.append({
            "id": i + 1,
            "x": random.randint(7, 91),
            "y": random.randint(16, 83),
            "speed": random.randint(10, 88),
            "type": random.choice(["car", "car", "car", "taxi", "bus"]),
        })
    return jsonify({
        "city": city,
        "center": {"lat": info["lat"], "lng": info["lng"]},
        "prediction": p,
        "ambulance": {"x": random.randint(8, 35), "y": random.randint(52, 76), "eta": random.choice([2, 3, 4]), "lane": random.choice(["الأيمن", "الأيسر"])},
        "cars": cars,
        "hotspots": [
            {"name": "نقطة تكدس", "x": 58, "y": 43, "level": p["level"]},
            {"name": "فعالية", "x": 76, "y": 24, "level": "مرتفع"},
            {"name": "مسار بديل", "x": 29, "y": 34, "level": "آمن"},
        ]
    })


@app.route('/api/ambulance-alert')
def ambulance_alert():
    eta = random.choice([2, 3, 4])
    lane = random.choice(["الأيمن", "الأيسر"])
    city = city_key()
    return jsonify({
        "eta": f"{eta} دقائق",
        "lane": lane,
        "route": f"مسار الإسعاف الذكي - {city}",
        "priority": "حرج",
        "message": f"تنبيه مروري: ستمر مركبة إسعاف خلال {eta} دقائق. يرجى إخلاء المسار {lane} تدريجيًا.",
    })


@app.route('/api/emergency-numbers')
def emergency_numbers():
    return jsonify(EMERGENCY_NUMBERS)


@app.route('/api/events')
def events():
    city = city_key()
    return jsonify(CITY_DATA[city]["events"])


@app.route('/api/services')
def services():
    city = city_key()
    service = request.args.get("service") or "مستشفى"
    names = ["المركز الأقرب", "الخدمة الأسرع", "خيار موصى به"]
    return jsonify({
        "city": city,
        "service": service,
        "items": [
            {"name": f"{service} - {names[i]}", "distance": f"{round(0.7 + i * 1.3 + random.random(), 1)} كم", "eta": f"{random.randint(3, 11)} دقائق", "status": random.choice(["متاح الآن", "ازدحام منخفض", "الأقرب لموقعك"])} for i in range(3)
        ]
    })


@app.route('/api/live-reports')
def live_reports():
    city = city_key()
    reports = [r for r in LIVE_REPORTS if r["city"] == city] or LIVE_REPORTS[:2]
    return jsonify(reports)


@app.route('/api/route-suggest', methods=['POST'])
def route_suggest():
    data = request.get_json(silent=True) or {}
    city = data.get('city') or 'جدة'
    start = data.get('start') or 'موقعي الحالي'
    end = data.get('end') or 'الوجهة'
    p = predict_score(city)
    return jsonify({
        "from": start,
        "to": end,
        "best_route": p['alternative_route'],
        "avoid": p['current_route'],
        "reason": p['reason'],
        "risk": p['score'],
        "confidence": p['confidence'],
        "time_saved": p['time_saved'],
        "summary": f"أفضل مسار من {start} إلى {end}: {p['alternative_route']}. يوصى بتجنب {p['current_route']} بسبب {p['reason']}. التوفير المتوقع {p['time_saved']}.",
    })


@app.route('/api/report', methods=['POST'])
def report():
    data = request.get_json(silent=True) or {}
    report_type = data.get('type', 'بلاغ مروري')
    city = data.get('city', 'جدة')
    road = data.get('road', 'الطريق الحالي')
    LIVE_REPORTS.insert(0, {"type": report_type, "road": road, "city": city, "time": "الآن", "impact": "قيد التحقق", "note": data.get('note') or "بلاغ من مستخدم قريب"})
    return jsonify({"ok": True, "message": f"تم نشر بلاغ {report_type} للسائقين القريبين من {road}.", "prediction": predict_score(city, report_type=report_type)})


@app.route('/api/nearest-medic')
def nearest_medic():
    city = city_key()
    info = CITY_DATA.get(city, CITY_DATA['جدة'])
    try:
        user_lat = float(request.args.get('lat') or info['lat'])
        user_lng = float(request.args.get('lng') or info['lng'])
    except ValueError:
        user_lat, user_lng = info['lat'], info['lng']

    urgency = request.args.get('urgency') or 'حادث مروري'
    refresh_token = request.args.get('refresh')

    # قائمة قابلة للتوسع: البيانات الأساسية + متطوعين + محاكاة مسعفين حية تتغير عند كل تحديث
    # عند وجود refresh من زر التحديث، يتم توليد أسماء ومواقع جديدة لإظهار تجربة أقرب للبيانات الحية.
    live_generated = live_medic_pool(city, user_lat, user_lng, refresh_token) if refresh_token else []
    combined_pool = MEDICS + MEDIC_VOLUNTEERS + live_generated
    pool = [m for m in combined_pool if m.get('city') == city and m.get('status', 'متاح') in ['متاح', 'في الطريق']]
    if not pool:
        pool = [m for m in combined_pool if m.get('status', 'متاح') in ['متاح', 'في الطريق']]

    ranked = []
    for medic in pool:
        distance = haversine_km(user_lat, user_lng, float(medic['lat']), float(medic['lng']))

        # عند الضغط على زر تحديث نضيف فرق بسيط جدًا لمحاكاة تغير الموقع المباشر للمسعفين
        # هذا يعطي إحساس بيانات حية: قد يتغير أقرب مسعف حسب تواجد الكادر واحتياج البلاغ.
        live_offset = random.uniform(-1.25, 1.25) if refresh_token else 0
        live_distance = max(0.4, distance + live_offset)

        availability_note = random.choice([
            'متاح الآن وقريب من البلاغ',
            'تحرك من نقطة قريبة',
            'جاهز للاستجابة',
            'ضمن نطاق موقع الحادث',
        ]) if refresh_token else ('الأقرب لموقع البلاغ' if distance < 5 else 'متاح ضمن نطاق المدينة')

        ranked.append({
            **medic,
            'distance_km': round(live_distance, 1),
            'eta': medic_eta(live_distance, urgency),
            'match_reason': availability_note,
            'need_level': 'حرج' if urgency in ['حادث مروري', 'حالة طارئة', 'مرور إسعاف'] else 'متوسط',
            'live_status': 'تحديث مباشر' if refresh_token else 'بيانات موقع حالية',
        })

    # في التحديث اليدوي لا نكرر نفس الاسم دائمًا: نرتب حسب المسافة بعد تغيرها اللحظي
    ranked.sort(key=lambda item: (item['distance_km'], random.random() if refresh_token else 0))

    return jsonify({
        'city': city,
        'urgency': urgency,
        'nearest': ranked[0] if ranked else None,
        'alternatives': ranked[1:4],
        'updated_at': datetime.now().strftime('%H:%M:%S'),
        'source': 'تحديث حي لمحاكاة GPS المسعفين حسب موقع البلاغ والاحتياج',
    })

@app.route('/api/medic-register', methods=['POST'])
def medic_register():
    data = request.get_json(silent=True) or {}
    city = data.get('city') or 'جدة'
    info = CITY_DATA.get(city, CITY_DATA['جدة'])
    name = data.get('name') or 'مسعف متطوع'
    specialty = data.get('spec') or data.get('specialty') or 'إسعافات أولية'
    try:
        lat = float(data.get('lat') or info['lat']) + random.uniform(-0.018, 0.018)
        lng = float(data.get('lng') or info['lng']) + random.uniform(-0.018, 0.018)
    except (TypeError, ValueError):
        lat, lng = info['lat'], info['lng']
    volunteer = {
        'id': 1000 + len(MEDIC_VOLUNTEERS) + 1,
        'name': name,
        'role': specialty,
        'city': city,
        'lat': lat,
        'lng': lng,
        'status': 'متاح',
        'shift': 'متطوع جديد - بانتظار التحقق',
        'phone': data.get('phone') or 'غير معلن',
        'rating': 4.6,
    }
    MEDIC_VOLUNTEERS.append(volunteer)
    return jsonify({
        'ok': True,
        'message': f'تم تسجيل {name} ضمن شبكة أقرب مسعف في {city}. سيتم التحقق من البيانات قبل التفعيل الكامل.',
        'medic': volunteer,
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
