import os
import re
import math
import base64
import requests
from datetime import datetime
from PIL import Image, ExifTags
from flask import Flask, request, jsonify, redirect, session
from flask_cors import CORS
from werkzeug.utils import secure_filename
from werkzeug.middleware.proxy_fix import ProxyFix 
from authlib.integrations.flask_client import OAuth

app = Flask(__name__)

# Render-এর Proxy ঠিক করার জন্য
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  
app.secret_key = os.environ.get("SECRET_KEY", "vision_toolkit_secret_key")

# SECURITY: Restrict CORS
allowed_origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "http://localhost,http://127.0.0.1,https://visionlangtoolkit.quarry.dpdns.org").split(",") if o.strip()]

# Local runs: allow any localhost/127.0.0.1 port and the "null" origin a page gets when opened from file://.
# On Render (RENDER is set by the platform) this stays off unless ALLOW_LOCAL_ORIGINS=1 is set.
allow_local = os.environ.get("ALLOW_LOCAL_ORIGINS", "0" if os.environ.get("RENDER") else "1") == "1"
if allow_local:
    allowed_origins += [re.compile(r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"), "null"]

CORS(app, resources={r"/*": {"origins": allowed_origins}}, supports_credentials=True)

# Where GitHub sends the user back, and where the callback then redirects them.
GITHUB_REDIRECT_URI = os.environ.get("GITHUB_REDIRECT_URI", "https://visionlangtoolkit.onrender.com/auth/github/callback")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "https://visionlangtoolkit.quarry.dpdns.org")

@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "Online", "message": "Render API is running!"})

# ==========================================
# GITHUB OAUTH SETUP
# ==========================================
oauth = OAuth(app)
github = oauth.register(
    name='github',
    client_id=os.environ.get("GITHUB_CLIENT_ID"),
    client_secret=os.environ.get("GITHUB_CLIENT_SECRET"),
    access_token_url='https://github.com/login/oauth/access_token',
    access_token_params=None,
    authorize_url='https://github.com/login/oauth/authorize',
    authorize_params=None,
    api_base_url='https://api.github.com/',
    client_kwargs={'scope': 'user:email'},
)

@app.route('/login/github')
def login_github():
    if not os.environ.get("GITHUB_CLIENT_ID") or not os.environ.get("GITHUB_CLIENT_SECRET"):
        return jsonify({"error": "GitHub login is not configured. Set GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET in your environment."}), 503
    return github.authorize_redirect(GITHUB_REDIRECT_URI)

@app.route('/auth/github/callback')
def auth_github_callback():
    token = github.authorize_access_token()
    resp = github.get('user', token=token)
    user_info = resp.json()
    return redirect(f"{FRONTEND_URL}?login=success&username={user_info.get('login')}")

# ==========================================
# EMAIL AUTHENTICATION ROUTES
# ==========================================
@app.route('/signup/email', methods=['POST'])
def signup_email():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    print(f"New User Registered: {email}")
    return jsonify({"status": "success", "message": f"Account created successfully for {email}! (Database pending)"}), 201

@app.route('/login/email', methods=['POST'])
def login_email():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    print(f"User Logged In: {email}")
    return jsonify({"status": "success", "message": f"Welcome back, {email}!"}), 200

# ==========================================
# EXIF HELPERS
# ==========================================
def _exif_text(value):
    if isinstance(value, bytes):
        value = value.decode("utf-8", "ignore")
    return str(value).replace("\x00", "").strip()


def _exif_number(value):
    try:
        return float(value)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def _exif_coord(dms, ref):
    """Convert ((d,),(m,),(s,)) plus 'N'/'S'/'E'/'W' into decimal degrees."""
    try:
        d = _exif_number(dms[0])
        m = _exif_number(dms[1])
        s = _exif_number(dms[2])
        if d is None or m is None or s is None:
            return None
        dec = d + m / 60 + s / 3600
        if str(ref).upper() in ("S", "W"):
            dec = -dec
        return round(dec, 6)
    except (TypeError, IndexError, KeyError):
        return None


def extract_exif(img):
    """Read camera EXIF from a Pillow image. Returns {} when there is none."""
    info = {}
    try:
        raw = img.getexif()
    except Exception:
        return info
    if not raw:
        return info

    make = raw.get(271)
    model = raw.get(272)
    camera = " ".join(t for t in (_exif_text(make) if make else "", _exif_text(model) if model else "") if t)
    if camera:
        info["camera"] = camera

    # Exposure settings live in the Exif sub-IFD (0x8769) on most cameras
    try:
        sub = raw.get_ifd(0x8769) or {}
    except Exception:
        sub = {}

    def tag(t):
        value = sub.get(t, raw.get(t))
        return value

    lens = tag(42036)
    if lens:
        info["lens"] = _exif_text(lens)

    date_taken = tag(36867) or raw.get(306)
    if date_taken:
        info["date_taken"] = _exif_text(date_taken)

    exposure = tag(33434)
    if exposure is not None:
        seconds = _exif_number(exposure)
        if seconds:
            info["exposure"] = f"{seconds:g} s" if seconds >= 0.5 else f"1/{round(1 / seconds)} s"

    aperture = tag(33437)
    if aperture is not None:
        fnum = _exif_number(aperture)
        if fnum:
            info["aperture"] = f"f/{fnum:g}"

    iso = tag(34855)
    if iso is not None:
        if isinstance(iso, (tuple, list)):
            iso = iso[0] if iso else None
        if iso is not None:
            info["iso"] = _exif_text(iso)

    focal = tag(37386)
    if focal is not None:
        mm = _exif_number(focal)
        if mm:
            info["focal_length"] = f"{mm:g} mm"

    software = raw.get(305)
    if software:
        info["software"] = _exif_text(software)

    try:
        gps = raw.get_ifd(0x8825) or {}
    except Exception:
        gps = {}
    if gps:
        lat = _exif_coord(gps.get(2), gps.get(1))
        lon = _exif_coord(gps.get(4), gps.get(3))
        if lat is not None and lon is not None:
            info["gps"] = f"{lat}, {lon}"

    return info


# ==========================================
# IMAGE ANALYSIS ROUTE
# ==========================================
@app.route('/analyze', methods=['POST'])
def analyze_api():
    try:
        if 'image' not in request.files:
            return jsonify({"error": "No image provided"}), 400

        file = request.files['image']

        if not file.content_type or not file.content_type.startswith('image/'):
            return jsonify({"error": "Invalid file type. Only images are allowed."}), 400

        filename = secure_filename(file.filename) or "unnamed_image"

        # 1. Calculate File Size
        file.seek(0, os.SEEK_END)
        file_size_bytes = file.tell()
        file.seek(0)
        file_size_kb = round(file_size_bytes / 1024, 2)
        file_size_mb = round(file_size_kb / 1024, 2)
        display_size = f"{file_size_mb} MB" if file_size_mb >= 1 else f"{file_size_kb} KB"

        # 2. Process Image
        img = Image.open(file.stream)
        width, height = img.size
        img_format = img.format or "Unknown"

        # 3. Advanced Color Space & Depth Detection
        mode = img.mode
        color_space_map = {
            '1': ('Black & White', '1-bit', False),
            'L': ('Grayscale', '8-bit', False),
            'P': ('Paletted', '8-bit', False),
            'RGB': ('RGB (True Color)', '24-bit', False),
            'RGBA': ('RGBA (True Color)', '32-bit', True),
            'CMYK': ('CMYK (Print)', '32-bit', False),
            'YCbCr': ('YCbCr (Video)', '24-bit', False),
            'LAB': ('L*a*b*', '24-bit', False),
            'HSV': ('HSV', '24-bit', False),
            'LA': ('Grayscale + Alpha', '16-bit', True),
            'PA': ('Paletted + Alpha', '16-bit', True)
        }
        
        c_space, c_depth, has_alpha = color_space_map.get(mode, (mode, 'Unknown', False))
        alpha_str = "Yes" if has_alpha else "No"

        # 4. Calculate Aspect Ratio & Orientation
        def get_aspect_ratio(w, h):
            r = math.gcd(w, h)
            return f"{w//r}:{h//r}" if r else "Unknown"

        aspect_ratio = get_aspect_ratio(width, height)
        
        if width > height:
            orientation = "Landscape"
        elif height > width:
            orientation = "Portrait"
        else:
            orientation = "Square"
        
        # 5. Resolution Categorization
        if width >= 3840: resolution_cat = "4K Ultra HD"
        elif width >= 1920: resolution_cat = "Full HD (1080p)"
        elif width >= 1280: resolution_cat = "HD (720p)"
        else: resolution_cat = "Standard Resolution"

        # 6. Extract Dominant Color Palette
        hex_colors = []
        try:
            img.thumbnail((50, 50), resample=Image.Resampling.NEAREST)
            img_rgb = img.convert('RGB')
            palette = img_rgb.quantize(colors=5).getpalette()

            max_len = len(palette) if palette else 0
            for i in range(0, min(15, max_len), 3):
                r, g, b = palette[i], palette[i+1], palette[i+2]
                hex_colors.append('#{:02x}{:02x}{:02x}'.format(r, g, b).upper())

            while len(hex_colors) < 5:
                hex_colors.append('#FFFFFF')
        except Exception as e:
            hex_colors = ["#FFFFFF"] * 5

        attributes = {
            "width": width,
            "height": height,
            "mode": c_space,
            "color_depth": c_depth,
            "has_alpha": alpha_str,
            "format": img_format,
            "orientation": orientation,
            "aspect_ratio": aspect_ratio,
            "filename": filename,
            "file_size": display_size,
            "colors": hex_colors,
            "resolution_category": resolution_cat,
            "exif": extract_exif(img),
            "timestamp": datetime.now().isoformat()
        }
            
        return jsonify(attributes)
        
    except Exception as e:
        print(f"CRITICAL ERROR: {str(e)}")
        return jsonify({"error": "An internal processing error occurred"}), 500

# ==========================================
# ALT TEXT ROUTE (open vision model via Hugging Face Inference Providers)
# ==========================================
HF_TOKEN = os.environ.get("HF_TOKEN")
HF_VISION_MODEL = os.environ.get("HF_VISION_MODEL", "Qwen/Qwen3-VL-8B-Instruct")
HF_ROUTER_URL = "https://router.huggingface.co/v1/chat/completions"
ALT_TEXT_PROMPT = (
    "Write alt text for this image in one or two plain sentences, for a screen reader. "
    "Describe what is shown, not the file or the photo itself. "
    "Do not start with 'Image of' or 'Photo of'. Reply with the alt text only."
)


@app.route('/alt-text', methods=['POST'])
def alt_text_api():
    if not HF_TOKEN:
        return jsonify({"error": "Alt text is not configured. Set HF_TOKEN in your environment."}), 503

    if 'image' not in request.files:
        return jsonify({"error": "No image provided"}), 400

    file = request.files['image']
    if not file.content_type or not file.content_type.startswith('image/'):
        return jsonify({"error": "Invalid file type. Only images are allowed."}), 400

    raw = file.read()
    data_url = f"data:{file.content_type};base64," + base64.b64encode(raw).decode("ascii")

    payload = {
        "model": HF_VISION_MODEL,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": ALT_TEXT_PROMPT},
                {"type": "image_url", "image_url": {"url": data_url}},
            ],
        }],
        "max_tokens": 120,
        "temperature": 0.2,
    }

    try:
        resp = requests.post(
            HF_ROUTER_URL,
            headers={"Authorization": f"Bearer {HF_TOKEN}"},
            json=payload,
            timeout=60,
        )
    except requests.RequestException:
        return jsonify({"error": "Could not reach the alt-text model service."}), 502

    if resp.status_code != 200:
        try:
            detail = resp.json().get("error") or resp.text[:200]
        except ValueError:
            detail = resp.text[:200]
        print(f"ALT TEXT ERROR {resp.status_code}: {detail}")
        return jsonify({"error": f"Alt-text model error ({resp.status_code}): {detail}"}), 502

    try:
        text = resp.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        return jsonify({"error": "The alt-text model returned an unexpected response."}), 502

    text = " ".join(str(text).split())
    if not text:
        return jsonify({"error": "The alt-text model returned an empty answer."}), 502

    return jsonify({"alt": text})


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
        
