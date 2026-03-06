from flask import Flask, render_template, request, jsonify
import os
import cv2
import numpy as np
from groq import Groq

# ---------------- GROQ CLIENT ----------------

client = Groq(
    api_key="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"
)

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# ---------------- SKIN TONE DETECTION ----------------

def detect_skin_tone(image_path):

    img = cv2.imread(image_path)

    if img is None:
        return "medium"

    avg_color = img.mean(axis=0).mean(axis=0)
    brightness = sum(avg_color) / 3

    if brightness > 170:
        return "fair"
    elif brightness > 120:
        return "medium"
    else:
        return "dark"


# ---------------- CLOTHING COLOR DETECTION ----------------

def detect_clothing_color(image_path):

    img = cv2.imread(image_path)

    if img is None:
        return "black"

    h, w, _ = img.shape

    # crop center region (shirt area)
    crop = img[int(h*0.3):int(h*0.7), int(w*0.3):int(w*0.7)]

    avg_color = crop.mean(axis=0).mean(axis=0)

    b, g, r = avg_color

    if r > g and r > b:
        return "red"
    elif g > r and g > b:
        return "green"
    elif b > r and b > g:
        return "blue"
    elif r > 200 and g > 200:
        return "yellow"
    elif r < 70 and g < 70 and b < 70:
        return "black"
    else:
        return "grey"


# ---------------- COLOR MATCHING ----------------

def color_match(skin):

    palette = {
        "fair": ["navy blue","emerald green","black"],
        "medium": ["maroon","olive green","royal blue"],
        "dark": ["white","mustard yellow","light grey"]
    }

    return palette.get(skin,["black","blue"])


# ---------------- BODY STYLE ----------------

def body_style(height):

    try:
        height = int(height)
    except:
        height = 170

    if height < 165:
        return "Slim fit outfits and vertical stripes"

    elif height > 180:
        return "Layered outfits and long coats"

    else:
        return "Modern regular fit styles"


# ---------------- TRENDING STYLES ----------------

def trending_styles():

    return [
        "Oversized streetwear",
        "Minimal monochrome outfits",
        "Athleisure fashion",
        "Vintage denim style",
        "Smart casual layering"
    ]


# ---------------- OUTFIT RECOMMENDATION ----------------

def recommend_outfit(gender, occasion, color, skin, height):

    recommended_colors = color_match(skin)

    style = body_style(height)

    preview_images = {

        "party":[
        "https://images.unsplash.com/photo-1503342217505-b0a15ec3261c",
        "https://images.unsplash.com/photo-1593030761757-71fae45fa0e7"
        ],

        "formal":[
        "https://images.unsplash.com/photo-1520975916090-3105956dac38",
        "https://images.unsplash.com/photo-1593032465171-8f4c3e99c6c8"
        ],

        "casual":[
        "https://images.unsplash.com/photo-1520975922203-b8a4c4c72e2d",
        "https://images.unsplash.com/photo-1503342217505-b0a15ec3261c"
        ]

    }

    images = preview_images.get(occasion, preview_images["casual"])

    outfit = f"""
Detected Clothing Color: {color}

Recommended Colors:
{', '.join(recommended_colors)}

Suggested Outfit
Top: {color} shirt or jacket
Bottom: Dark jeans or chinos
Shoes: White sneakers

Accessories: Stylish watch

Style Tip: {style}
"""

    return outfit, images, recommended_colors, style


# ---------------- SHOPPING LINKS ----------------

def get_shopping_links(color):

    products = [

        {
            "name": f"{color.capitalize()} Shirt",
            "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab",
            "link": f"https://www.myntra.com/{color}%20shirt"
        },

        {
            "name": "Slim Fit Jeans",
            "image": "https://images.unsplash.com/photo-1503342217505-b0a15ec3261c",
            "link": "https://www.flipkart.com/search?q=slim+fit+jeans"
        },

        {
            "name": "White Sneakers",
            "image": "https://images.unsplash.com/photo-1549298916-b41d501d3772",
            "link": "https://www.flipkart.com/search?q=white+sneakers+men"
        }

    ]

    return products


# ---------------- AI OUTFIT GENERATOR ----------------

def generate_outfit_description(gender, occasion, skin, color):

    prompt = f"""
Suggest a stylish outfit.

Gender: {gender}
Occasion: {occasion}
Skin tone: {skin}
Preferred color: {color}

Format:

Top:
Bottom:
Shoes:
Accessories:
Style Tip:
"""

    try:

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role":"user","content":prompt}]
        )

        return response.choices[0].message.content.strip()

    except:

        return "AI outfit suggestion unavailable."


# ---------------- AI FASHION ADVICE ----------------

def generate_fashion_advice(gender, occasion, skin, color):

    prompt = f"""
You are a professional fashion stylist.

User Details:
Gender: {gender}
Occasion: {occasion}
Skin tone: {skin}
Preferred color: {color}

Give short advice under 4 lines.
"""

    try:

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role":"user","content":prompt}]
        )

        return response.choices[0].message.content.strip()

    except:

        return "AI advice unavailable."


# ---------------- CHATBOT ----------------

def fashion_chatbot(user_message):

    msg = user_message.lower()

    # ---- PRODUCT LINKS RESPONSE ----
    if "link" in msg or "buy" in msg or "shop" in msg:

        products = get_shopping_links("black")

        response = "Here are some outfit shopping options:\n\n"

        for item in products:

            response += f"{item['name']}\n"
            response += f"{item['link']}\n\n"

        return response


    # ---- AI STYLIST RESPONSE ----
    try:

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role":"system","content":"You are a helpful fashion stylist."},
                {"role":"user","content":user_message}
            ],
            temperature=0.7,
            max_tokens=300
        )

        reply = response.choices[0].message.content

        return reply.strip()

    except Exception as e:

        print("CHATBOT ERROR:",e)

        return "Sorry, I couldn't generate a suggestion."


# ---------------- VIRTUAL OUTFIT ----------------

def generate_virtual_outfit(color, occasion):

    prompt = f"""
full body fashion model wearing a stylish {color} outfit for a {occasion} event,
modern street fashion,
high quality fashion photography,
studio lighting,
fashion magazine style
"""

    return prompt.replace(" ", "%20")


# ---------------- HOME ROUTE ----------------

@app.route("/")
def home():

    trends = trending_styles()

    return render_template("index.html", trends=trends)


# ---------------- RECOMMEND ROUTE ----------------

@app.route("/recommend", methods=["POST"])
def recommend():

    gender = request.form.get("gender")
    occasion = request.form.get("occasion")
    height = request.form.get("height")
    user_photo = None

    photo = request.files.get("photo")

    skin = "medium"
    color = "black"

    if photo and photo.filename != "":

        filepath = os.path.join(UPLOAD_FOLDER, photo.filename)
        photo.save(filepath)

        skin = detect_skin_tone(filepath)
        color = detect_clothing_color(filepath)
        user_photo = filepath

    outfit, images, colors, style = recommend_outfit(
        gender, occasion, color, skin, height
    )

    ai_outfit = generate_outfit_description(
        gender, occasion, skin, color
    )

    advice = generate_fashion_advice(
        gender, occasion, skin, color
    )

    products = get_shopping_links(color)

    virtual_prompt = generate_virtual_outfit(color, occasion)

    return render_template(
    "result.html",
    gender=gender,
    occasion=occasion,
    color=color,
    skin=skin,
    height=height,
    outfit=outfit,
    ai_outfit=ai_outfit,
    images=images,
    advice=advice,
    colors=colors,
    style=style,
    products=products,
    virtual_prompt=virtual_prompt,
    user_photo=user_photo
)


# ---------------- CHAT ROUTE ----------------

@app.route("/chat", methods=["POST"])
def chat():

    try:

        data = request.get_json()

        user_message = data.get("message")

        reply = fashion_chatbot(user_message)

        return jsonify({"reply": reply})

    except Exception as e:

        print("CHAT ERROR:", e)

        return jsonify({"reply":"AI service error"})


# ---------------- RUN SERVER ----------------

if __name__ == "__main__":
    app.run(debug=True)