
from flask import Flask, render_template, request, jsonify
import requests
import base64
import io
import html
from PIL import Image, ImageOps, UnidentifiedImageError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "moondream:latest"


# ==================================
# ฐานข้อมูลสูตรอาหาร
# ค่าพลังงานและสารอาหารเป็นค่าประมาณ
# ต่อ 1 จาน
# ==================================

RECIPES = {

    "ข้าวกะเพราหมูสับไข่ดาว": {
        "aliases": [
            "ข้าวกระเพราหมูสับไข่ดาว",
            "กะเพราหมูสับไข่ดาว",
            "กระเพราหมูสับไข่ดาว"
        ],
        "ingredients": [
            "ข้าวสวย 150 กรัม",
            "หมูสับ 100 กรัม",
            "ไข่ไก่ 1 ฟอง",
            "ใบกะเพรา 1 กำมือ",
            "กระเทียม 3 กลีบ",
            "พริก 3 เม็ด",
            "น้ำมัน 2 ช้อนโต๊ะ",
            "น้ำปลา 1 ช้อนชา",
            "ซอสปรุงรส 1 ช้อนชา"
        ],
        "steps": [
            "โขลกกระเทียมและพริกพอหยาบ",
            "ตั้งกระทะ ใส่น้ำมันเล็กน้อย แล้วผัดกระเทียมกับพริก",
            "ใส่หมูสับ ผัดจนสุกทั่วถึง",
            "ปรุงรสด้วยน้ำปลาและซอสปรุงรส",
            "ใส่ใบกะเพรา ผัดให้เข้ากันแล้วปิดไฟ",
            "ทอดไข่ดาวให้สุกตามต้องการ เสิร์ฟพร้อมข้าวสวย"
        ],
        "nutrition": {
            "calories": "ประมาณ 650 kcal",
            "protein": "ประมาณ 32 กรัม",
            "carbs": "ประมาณ 52 กรัม",
            "fat": "ประมาณ 32 กรัม"
        },
        "english": [
            "Cooked rice: 150 g",
            "Minced pork: 100 g",
            "Egg: 1",
            "Holy basil: 1 handful",
            "Garlic: 3 cloves",
            "Chili: 3 pieces",
            "Cooking oil: 2 tablespoons",
            "Fish sauce: 1 teaspoon",
            "Seasoning sauce: 1 teaspoon"
        ],
        "english_steps": [
            "Crush the garlic and chili.",
            "Heat a little oil and stir-fry the garlic and chili.",
            "Add minced pork and cook thoroughly.",
            "Season with fish sauce and seasoning sauce.",
            "Add holy basil and stir briefly.",
            "Fry the egg and serve with cooked rice."
        ]
    },

    "ข้าวผัดไข่": {
        "aliases": [
            "ข้าวผัด",
            "ข้าวผัดใส่ไข่"
        ],
        "ingredients": [
            "ข้าวสวย 200 กรัม",
            "ไข่ไก่ 1 ฟอง",
            "แครอทหั่นเต๋า 30 กรัม",
            "ต้นหอม 1 ต้น",
            "กระเทียม 2 กลีบ",
            "น้ำมัน 1 ช้อนโต๊ะ",
            "ซีอิ๊วขาว 1 ช้อนชา"
        ],
        "steps": [
            "สับกระเทียมและหั่นผักเตรียมไว้",
            "ตั้งกระทะ ใส่น้ำมันและผัดกระเทียม",
            "ตอกไข่ลงไปแล้วยีให้สุก",
            "ใส่ข้าวสวยและแครอทลงไปผัด",
            "ปรุงรสด้วยซีอิ๊วขาว",
            "ใส่ต้นหอม ผัดให้เข้ากันแล้วตักเสิร์ฟ"
        ],
        "nutrition": {
            "calories": "ประมาณ 430 kcal",
            "protein": "ประมาณ 12 กรัม",
            "carbs": "ประมาณ 65 กรัม",
            "fat": "ประมาณ 13 กรัม"
        },
        "english": [
            "Cooked rice: 200 g",
            "Egg: 1",
            "Diced carrot: 30 g",
            "Spring onion: 1",
            "Garlic: 2 cloves",
            "Cooking oil: 1 tablespoon",
            "Soy sauce: 1 teaspoon"
        ],
        "english_steps": [
            "Prepare the garlic and vegetables.",
            "Heat oil in a pan and stir-fry the garlic.",
            "Add the egg and scramble until cooked.",
            "Add rice and carrot and stir-fry.",
            "Season with soy sauce.",
            "Add spring onion and serve."
        ]
    },

    "ข้าวไข่เจียวหมูสับ": {
        "aliases": [
            "ไข่เจียวหมูสับ",
            "ข้าวไข่เจียว"
        ],
        "ingredients": [
            "ข้าวสวย 150 กรัม",
            "ไข่ไก่ 2 ฟอง",
            "หมูสับ 50 กรัม",
            "น้ำปลา 1 ช้อนชา",
            "น้ำมันสำหรับทอด 1 ช้อนโต๊ะ"
        ],
        "steps": [
            "ตอกไข่ใส่ชาม",
            "ใส่หมูสับและน้ำปลา",
            "ตีส่วนผสมให้เข้ากัน",
            "ตั้งกระทะใส่น้ำมันให้ร้อน",
            "เทไข่ลงทอดจนสุกทั้งสองด้าน",
            "ตักขึ้นพักน้ำมันและเสิร์ฟพร้อมข้าวสวย"
        ],
        "nutrition": {
            "calories": "ประมาณ 520 kcal",
            "protein": "ประมาณ 25 กรัม",
            "carbs": "ประมาณ 45 กรัม",
            "fat": "ประมาณ 25 กรัม"
        },
        "english": [
            "Cooked rice: 150 g",
            "Eggs: 2",
            "Minced pork: 50 g",
            "Fish sauce: 1 teaspoon",
            "Cooking oil: 1 tablespoon"
        ],
        "english_steps": [
            "Crack the eggs into a bowl.",
            "Add minced pork and fish sauce.",
            "Beat the mixture until combined.",
            "Heat oil in a pan.",
            "Pour in the egg mixture and fry both sides until cooked.",
            "Drain excess oil and serve with cooked rice."
        ]
    }
}


# ==================================
# แปลงค่าทางโภชนาการเป็นภาษาอังกฤษ
# ==================================

def nutrition_to_english(value):
    return (
        value
        .replace("ประมาณ ", "about ")
        .replace("กรัม", "g")
    )


# ==================================
# แปลภาษาอังกฤษเป็นภาษาไทย
# ==================================

def translate_to_thai(text):
    try:
        response = requests.get(
            "https://api.mymemory.translated.net/get",
            params={
                "q": text,
                "langpair": "en|th"
            },
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        translated = data.get(
            "responseData", {}
        ).get("translatedText", "")

        if translated and str(data.get("responseStatus")) == "200":
            return html.unescape(translated)

        return "ไม่สามารถแปลภาษาไทยได้ในขณะนี้"

    except requests.exceptions.RequestException:
        return "ไม่สามารถเชื่อมต่อบริการแปลภาษาได้"


# ==================================
# ค้นหาสูตรอาหาร
# ==================================

def find_recipe(dish_name):
    search_name = dish_name.strip().lower()

    for name, recipe in RECIPES.items():

        if search_name == name.lower():
            return name, recipe

        for alias in recipe["aliases"]:
            if search_name == alias.lower():
                return name, recipe

    return None, None


# ==================================
# ตรวจสอบความสอดคล้องระหว่างภาพกับเมนู
# ==================================

def check_recipe_match(recipe_name, analysis_text):

    if not analysis_text:
        return ""

    text = analysis_text.lower()

    required_ingredients = {
        "ข้าวกะเพราหมูสับไข่ดาว": [
            ["minced pork", "ground pork", "pork"],
            ["holy basil", "thai basil"]
        ],
        "ข้าวผัดไข่": [
            ["rice", "fried rice"],
            ["egg"]
        ],
        "ข้าวไข่เจียวหมูสับ": [
            ["egg", "omelette", "omelet"],
            ["minced pork", "ground pork", "pork"]
        ]
    }

    required_groups = required_ingredients.get(
        recipe_name, []
    )

    if not required_groups:
        return ""

    for group in required_groups:

        found = any(
            keyword in text
            for keyword in group
        )

        if not found:
            return (
                "ข้อควรตรวจสอบ: ภาพที่ AI วิเคราะห์ยังไม่พบข้อมูลยืนยัน "
                "วัตถุดิบหลักบางอย่างของเมนูที่เลือก "
                "โปรดตรวจสอบชื่อเมนูและสูตรอาหารอีกครั้ง "
                "เนื่องจากวัตถุดิบอาจถูกบังหรือมองไม่เห็นในภาพ"
            )

    return ""


# ==================================
# หน้าเว็บไซต์
# ==================================

@app.route("/")
def index():
    return render_template("index.html")


# ==================================
# วิเคราะห์ภาพอาหารด้วย AI Vision
# ==================================

@app.route("/analyze", methods=["POST"])
def analyze():

    if "image" not in request.files:
        return jsonify({
            "success": False,
            "error": "กรุณาเลือกรูปอาหาร"
        }), 400

    image = request.files["image"]

    if image.filename == "":
        return jsonify({
            "success": False,
            "error": "กรุณาเลือกรูปอาหาร"
        }), 400

    try:
        if not image.mimetype or not image.mimetype.startswith("image/"):
            return jsonify({
                "success": False,
                "error": "กรุณาเลือกไฟล์รูปภาพ"
            }), 400

        image_bytes = image.read()

        if not image_bytes:
            return jsonify({
                "success": False,
                "error": "ไฟล์รูปภาพว่างเปล่า"
            }), 400

        try:
            with Image.open(io.BytesIO(image_bytes)) as img:

                img = ImageOps.exif_transpose(img)
                img.thumbnail(
                    (384, 384),
                    Image.Resampling.LANCZOS
                )
                img = img.convert("RGB")

                output = io.BytesIO()
                img.save(
                    output,
                    format="JPEG",
                    quality=65
                )

                image_base64 = base64.b64encode(
                    output.getvalue()
                ).decode("utf-8")

        except (UnidentifiedImageError, OSError):
            return jsonify({
                "success": False,
                "error": "ไม่สามารถอ่านรูปภาพได้ กรุณาเลือกรูปใหม่"
            }), 400

        prompt = """
Look carefully at this food image.

Describe only the food and ingredients
that are clearly visible.

Do not guess uncertain ingredients.
Do not invent nutrition facts.

Write a short description in English only.
"""

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "images": [image_base64],
                "stream": False,
                "options": {
                    "num_ctx": 512,
                    "num_predict": 100,
                    "temperature": 0.1
                }
            },
            timeout=(10, 300)
        )

        response.raise_for_status()

        result = response.json().get(
            "response", ""
        ).strip()

        if not result:
            return jsonify({
                "success": False,
                "error": "AI ไม่สามารถวิเคราะห์ภาพได้"
            }), 500

        thai_result = translate_to_thai(result)

        return jsonify({
            "success": True,
            "result": "ภาษาไทย: " + thai_result +
                      "\nEnglish: " + result,
            "analysis_text": result
        })

    except requests.exceptions.ConnectionError:
        return jsonify({
            "success": False,
            "error": "ไม่สามารถเชื่อมต่อ Ollama ได้ กรุณาเปิด Ollama"
        }), 500

    except requests.exceptions.Timeout:
        return jsonify({
            "success": False,
            "error": "AI ใช้เวลานานเกินไป กรุณาลองใหม่"
        }), 500

    except Exception:
        app.logger.exception("Analyze Error")
        return jsonify({
            "success": False,
            "error": "เกิดข้อผิดพลาดในการวิเคราะห์ กรุณาลองใหม่"
        }), 500


# ==================================
# ดึงสูตรอาหารจากฐานข้อมูล
# ==================================

@app.route("/recipe", methods=["POST"])
def generate_recipe():

    data = request.get_json(silent=True) or {}

    dish_name = data.get("dish_name", "")
    analysis_text = data.get("analysis_text", "")

    if not isinstance(dish_name, str):
        return jsonify({
            "success": False,
            "error": "ชื่อเมนูไม่ถูกต้อง"
        }), 400

    if not isinstance(analysis_text, str):
        analysis_text = ""

    analysis_text = analysis_text[:2000]
    dish_name = dish_name.strip()

    if not dish_name:
        return jsonify({
            "success": False,
            "error": "กรุณากรอกชื่อเมนูอาหาร"
        }), 400

    if len(dish_name) > 100:
        return jsonify({
            "success": False,
            "error": "ชื่อเมนูยาวเกินไป"
        }), 400

    recipe_name, recipe = find_recipe(dish_name)

    if not recipe:
        return jsonify({
            "success": False,
            "error": (
                "ยังไม่มีสูตรเมนูนี้ในฐานข้อมูล "
                "เมนูที่รองรับ ได้แก่ ข้าวกะเพราหมูสับไข่ดาว "
                "ข้าวผัดไข่ และข้าวไข่เจียวหมูสับ"
            )
        }), 404

    # ตรวจสอบความสอดคล้องระหว่างภาพกับเมนู
    warning = check_recipe_match(
        recipe_name,
        analysis_text
    )

    # ==================================
    # สร้างเนื้อหาภาษาไทย
    # ==================================

    thai_text = []

    thai_text.append("วัตถุดิบ (สำหรับ 1 จาน)")

    for item in recipe["ingredients"]:
        thai_text.append("- " + item)

    thai_text.append("")
    thai_text.append("วิธีทำ")

    for index, step in enumerate(recipe["steps"], 1):
        thai_text.append(
            str(index) + ". " + step
        )

    thai_text.append("")
    thai_text.append("คุณค่าทางโภชนาการโดยประมาณต่อ 1 จาน")
    thai_text.append(
        "พลังงาน: " + recipe["nutrition"]["calories"]
    )
    thai_text.append(
        "โปรตีน: " + recipe["nutrition"]["protein"]
    )
    thai_text.append(
        "คาร์โบไฮเดรต: " + recipe["nutrition"]["carbs"]
    )
    thai_text.append(
        "ไขมัน: " + recipe["nutrition"]["fat"]
    )

    thai_text.append("")
    thai_text.append(
        "หมายเหตุ: คุณค่าทางโภชนาการเป็นค่าประมาณ "
        "อาจเปลี่ยนแปลงตามปริมาณวัตถุดิบและวิธีปรุง"
    )

    # ==================================
    # สร้างเนื้อหาภาษาอังกฤษ
    # ==================================

    english_text = []

    english_text.append("INGREDIENTS (1 serving)")

    for item in recipe["english"]:
        english_text.append("- " + item)

    english_text.append("")
    english_text.append("COOKING STEPS")

    for index, step in enumerate(recipe["english_steps"], 1):
        english_text.append(
            str(index) + ". " + step
        )

    english_text.append("")
    english_text.append("ESTIMATED NUTRITION PER SERVING")

    english_text.append(
        "Calories: " +
        nutrition_to_english(recipe["nutrition"]["calories"])
    )

    english_text.append(
        "Protein: " +
        nutrition_to_english(recipe["nutrition"]["protein"])
    )

    english_text.append(
        "Carbohydrates: " +
        nutrition_to_english(recipe["nutrition"]["carbs"])
    )

    english_text.append(
        "Fat: " +
        nutrition_to_english(recipe["nutrition"]["fat"])
    )

    english_text.append("")
    english_text.append(
        "Nutrition values are estimates and may vary "
        "depending on ingredients and cooking methods."
    )

    return jsonify({
        "success": True,
        "dish_name": recipe_name,
        "recipe": "\n".join(thai_text),
        "english": "\n".join(english_text),
        "warning": warning
    })


# ==================================
# ตรวจสอบไฟล์ใหญ่เกินกำหนด
# ==================================

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "success": False,
        "error": "ไฟล์มีขนาดใหญ่เกิน 10 MB"
    }), 413


# ==================================
# เริ่มต้น Flask
# ==================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False,
        threaded=False
    )
