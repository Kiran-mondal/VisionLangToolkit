<div align="center">
  <img src="VisionLangWeb/visionlangtoolkit_logo.svg" alt="VisionLangToolkit Logo" width="250" style="border-radius: 20px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);" />
  
#  VisionLangToolkit

  **অ্যাডভান্সড ইমেজ অ্যানালাইসিস অ্যান্ড কালার এক্সট্রাকশন টুল**

  [![Frontend deployment](https://img.shields.io/badge/Frontend-Vercel-black?logo=vercel)](#)
  [![Backend deployment](https://img.shields.io/badge/Backend-Render-black?logo=render)](#)
  [![Python version](https://img.shields.io/badge/Python-3.13+-blue.svg?logo=python)](#)
</div>


## 📌 প্রজেক্ট সম্পর্কে

🎯 VisionLangToolkit হলো একটি পেশাদার ওয়েব-ভিত্তিক SaaS অ্যাপ্লিকেশন যা ইমেজগুলোকে নির্বিঘ্নে প্রসেস এবং অ্যানালিসিস করার জন্য ডিজাইন করা হয়েছে। এটি রেজোলিউশন, ফরম্যাট, অ্যাসপেক্ট রেশিও এবং ওরিয়েন্টেশনের মতো টেকনিক্যাল মেটাডেটা এক্সট্রাক্ট করে।

প্ল্যাটফর্মটিতে একটি রেসপন্সিভ ইউজার ইন্টারফেস, সুরক্ষিত অথেনটিকেশন (GitHub OAuth & Email) এবং একটি ইন্টারেক্টিভ লাইভ মোবাইল প্রিভিউ সেকশন রয়েছে।

## ✨ ফিচারসমূহ

- 📊 **ইমেজ মেটাডেটা এক্সট্রাকশন:** তাৎক্ষণিকভাবে ফাইল সাইজ, রেজোলিউশন, ফরম্যাট (PNG/JPG/WEBP), ওরিয়েন্টেশন (Landscape/Portrait) এবং অ্যাসপেক্ট রেশিও রিট্রিভ করে।
- 🎨 **স্মার্ট কালার প্যালেট:** আপলোড করা ইমেজ থেকে শীর্ষ 5টি প্রধান রঙ শনাক্ত করে এবং `TheColorAPI` ব্যবহার করে সেগুলোর সঠিক নাম নিয়ে আসে।
- 📋 **ক্লিক-টু-কপি হেক্স কোড:** ইন্টারেক্টিভ কালার সোয়াচ যা ব্যবহারকারীদের তাৎক্ষণিকভাবে হেক্স কোডগুলো ক্লিপবোর্ডে কপি করার সুযোগ দেয়।
- 🔐 **অথেনটিকেশন সিস্টেম:** ইন্টিগ্রেটেড GitHub OAuth এবং Email-ভিত্তিক ডামি রেজিস্ট্রেশন ফ্লো।
- 📱 **লাইভ আইফোন প্রিভিউ:** ড্যাশবোর্ডের ভেতরে সরাসরি গেম/প্রজেক্ট URL টেস্ট করার জন্য এমবেডেড ইন্টারেক্টিভ আইফোন মকআপ ফ্রেম।
- 💾 **এক্সপোর্ট ডেটা:** অ্যানালিসিস করা ইমেজ মেটাডেটা একটি JSON ফাইল হিসেবে এক্সপোর্ট করার অপশন।

## 🛠️ টেক স্ট্যাক

**🖥️ ফ্রন্টএন্ড:**
- 🌐 HTML5, Vanilla JavaScript
- 🎨 Tailwind CSS (via CDN)
- ☁️ **Vercel**-এ হোস্ট করা

**⚙️ ব্যাকএন্ড:**
- 🐍 Python, Flask
- 🖼️ ইমেজ প্রসেসিংয়ের জন্য Pillow (PIL)
- 🔑 Authlib (GitHub OAuth ইন্টিগ্রেশনের জন্য)
- ☁️ **Railway**-এ হোস্ট করা

## 🚀 কুইক স্টার্ট

### 🌐 লাইভ ডেমো
👉 **[এখনই VisionLangToolkit ট্রাই করুন](https://visionlangtoolkit.quarry.dpdns.org/)**

## 💻 লোকাল ইনস্টলেশন

### 📥 ক্লোন এবং সেটআপ:
```bash
git clone https://github.com/Kiran-mondal/VisionLangToolkit.git
cd VisionLangToolkit
pip install -r requirements.txt
python main.py
```

### ⚙️ কনফিগারেশন:
একটি `.env` ফাইল তৈরি করুন এবং আপনার GitHub Client ID ও Secret যোগ করুন:
```env
GITHUB_CLIENT_ID=your_client_id
GITHUB_CLIENT_SECRET=your_client_secret
```

### 🖥️ ফ্রন্টএন্ড সেটআপ:
আপনার পছন্দের ওয়েব ব্রাউজারে কেবল `index.html` খুলুন অথবা VS Code-এ একটি লাইভ সার্ভার এক্সটেনশন ব্যবহার করুন।

## 📖 API ডকুমেন্টেশন

VisionLangToolkit ইমেজ অ্যানালিসিসের জন্য একটি RESTful API এন্ডপয়েন্ট অফার করে। বিস্তারিত এন্ডপয়েন্ট স্পেসিফিকেশনের জন্য ডকুমেন্টেশন দেখুন।

### 📊 কোর এন্ডপয়েন্টসমূহ:
- 🔍 `/analyze` - ইমেজ মেটাডেটা এক্সট্রাকশন
- 🎨 `/colors` - প্রধান রঙ শনাক্তকরণ
- 📥 `/upload` - সুরক্ষিত ইমেজ আপলোড

## 📦 ল্যাঙ্গুয়েজ কম্পোজিশন

- 🌐 HTML: 78.1%
- 🐍 Python: 15%
- 💻 C#: 5.1%
- 🔧 Shell: 1.4%

## 📝 লাইসেন্স

© 2026 VisionLangToolkit. সর্বস্বত্ব সংরক্ষিত।

---

<div align="center">
  <p>Kiran Mondal-এর তৈরি ❤️ দিয়ে।</p>
</div>
