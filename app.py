"""Anniversary website backend.
Run:  pip install -r requirements.txt  ->  python app.py  ->  open http://127.0.0.1:5000
"""
import json
import os
import threading
from datetime import datetime

from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder="public", static_url_path="")
WISHES_FILE = os.path.join(os.path.dirname(__file__), "wishes.json")
lock = threading.Lock()

# ===== EDIT YOUR CONTENT HERE =====
CONFIG = {
    "names": "Jeylog & Chi",
    "letterRecipient": "Jeylog",
    "startDate": "2025-12-01T00:00:00",  
    "unlockYear": 2026,
    "unlockMonth": 11,
    "unlockDay": 30,
    "unlockHour": 20,
    "unlockMinute": 43,
    "counterDays": 0,
    "counterHours": 0,
    "counterDaysDate": "2026-11-30T00:00:00",

    "story": [
        "I never knew that one ordinary day could introduce me to someone who would become so important.",
        "Every conversation made the distance feel smaller and made me want to know you even more.",
        "Somewhere between inside jokes and late-night talks, you became my favorite place to be.",
        "Our story is still growing, and every day with you gives me another reason to be grateful.",
    ],
    "favorites": [
        {"icon": "☁", "title": "Just being together", "text": "Even in silence, being beside you feels like the happiest place to be."},
        {"icon": "☾", "title": "Our late-night talks", "text": "The conversations that start casually and somehow become our favorite memories."},
        {"icon": "☕", "title": "Simple dates", "text": "Ordinary places become special because I get to experience them with you."},
        {"icon": "☀", "title": "The little things you do", "text": "Your random care, small surprises, and everyday kindness mean everything to me."},
        {"icon": "♡", "title": "Your hugs", "text": "No matter how long or short, they always make me feel safe and loved."},
        {"icon": "☺", "title": "Your smile", "text": "It can turn an ordinary moment—and sometimes my whole day—around."},
        {"icon": "♫", "title": "Our inside jokes", "text": "Nobody else would understand us, and that is exactly what makes them ours."},
        {"icon": "🌙", "title": "Goodnight moments", "text": "Even after a busy or difficult day, ending it with you feels comforting."},
        {"icon": "✦", "title": "The memories we make", "text": "Big or small, every moment becomes more meaningful because we share it."},
        {"icon": "⌂", "title": "Feeling at home", "text": "Not a place, but a feeling I find whenever I am with you."},
        {"icon": "☁", "title": "Our quiet companionship", "text": "We do not always need words. Sometimes just knowing you are there is enough."},
        {"icon": "∞", "title": "Simply choosing us", "text": "Through every kind of moment, I love being us—and I would choose you again."},
    ],
    "song": {
        "quote": "Palayo sa Mundo",
        "author": "Jolianne, Arthur Nery",
        "audioUrl": "https://open.spotify.com/track/4FVZYiCvdLIX8NpcY0lzda"
    },
    "songStory": "Every time I hear this song, I immediately think of you and all the memories we've made together. It has become my comfort song whenever I miss you or simply want to feel close to you. Especially when I remember our Tagaytay trip, that unexpected little escape with Ate and Kuya. It will always be one of my favorite memories of us, and somehow, this song brings me right back to that moment. I think that's why this song means so much to me. It reminds me that no matter how tiring or difficult the world gets, all I really want is to escape from everything and spend time with you. If I could choose someone to get away from the world with, it would always be you. I hope this song reminds you of us, too, and brings back all the little moments that made us happy. Here's to making more memories together, baby, and to having more reasons to smile whenever we hear this song. I love you so much. ❤️",
    "playlist": [
        {"title": "Nahanap Kita", "artist": "Amiel Sol", "audioUrl": "https://open.spotify.com/track/0GD9U8EM8xcPvuaA50Wzpe?si=6d38cf73bbb9404e"},
        {"title": "Panaginip", "artist": "nicole", "audioUrl": "https://open.spotify.com/track/6wcjLOGIdmw8BUaRho4c9L?si=a9198223bb764008"},
        {"title": "Simoy", "artist": "Rob Daniel",  "audioUrl": "https://open.spotify.com/track/7gJGejlrwrz4GVGBIy2bTs?si=b597061f23df49e2"},
        {"title": "Tahanan", "artist": "El Manu", "audioUrl": "https://open.spotify.com/track/0JO9VhYHF6EI0KSw9xLI6A?si=7a67594c7d614692"},
        {"title": "Paraluman", "artist": "Adie", "audioUrl": "https://open.spotify.com/track/2jbf9EytR7fzpSrPWAYCf9?si=1f041c8930b744c6"},
        {"title": "Co-Pilot", "artist": "Just Hush, Jolo, Rjay Ty", "audioUrl": "https://open.spotify.com/track/3q2Sp5xZP5nvBbmIQTxvYA?si=c015964df1fa4174"},
        {"title": "Star Song", "artist": "Rob Daniel", "audioUrl": "https://open.spotify.com/track/6YaSVhGmUsxyDjMlZQ4Vle?si=76a01c556252496b"},
        {"title": "Ikot", "artist": "Over October", "audioUrl": "https://open.spotify.com/track/0FofAMA3zMEehQnEjtyRLv?si=9c0ddfa74b1f45a9"},
        {"title": "Aphrodite", "artist": "The Ridleys", "audioUrl": "https://open.spotify.com/track/5pek4R29HVwMaWgzpV64f3?si=d946c6d341c24f25"},
        {"title": "Balisong - Transformed", "artist": "Rico Blanco", "audioUrl": "https://open.spotify.com/track/2s9DQB5ftRcdIRpj3n3pDR?si=ed7a8d06e6cf4747"},
        {"title": "Hiwaga", "artist": "Tatin DC", "audioUrl": "https://open.spotify.com/track/1dWZwFAgsCwu0WmjtdEtno?si=65df0c4ccd34482e"},
        {"title": "123", "artist": "Over October", "audioUrl": "https://open.spotify.com/track/0k1m7Ck2I8hWmt0VECKkKz?si=d7668d3032034361"},
        
    ],
    "promises": [
        "To keep choosing you, every single day.",
        "To love you even on your hardest days.",
        "To be more patient with you.",
        "To listen and understand your feelings.",
        "To keep making memories with you, no matter how simple.",
        "To make you feel loved and appreciated.",
        "To communicate instead of walking away.",
        "To admit my mistakes and learn from them.",
        "To support your dreams and celebrate your achievements.",
        "To be your safe space, your comfort, and your home.",
        "To be honest, even when it's hard.",
        "To choose understanding over pride.",
        "To be your partner in every sense of the word.",
        "To be your best friend, your girlfriend, your wife, your constant, your biggest fan, your kaaway and more.",
        "To grow with you and never stop learning how to love you better.",
        "To love you better, every day, in every little way. Always and forever.",
        "To respect your boundaries and make space for your feelings.",
        "To show up for you in the little things, not just the big moments.",
        "To keep making time for us, even when life gets busy.",
        "To say thank you and never take your love for granted.",
    ],
   
    "memories": [
        {"image": "images/1stpt.jpg"},
        {"image": "images/favplace.jpg"},
        {"image": "images/pic23.jpg"},
        {"image": "images/pic11.jpg"},
        {"image": "images/pic18.jpg"},
        {"image": "images/pic24.png"},
        {"image": "images/pic15.jpg"},
        {"image": "images/pic5.jpg"},
       
    ],
    "tapPhotos": [
        {"image": "images/pic7.jpg"},
        {"image": "images/pic4.jpg"},
        {"image": "images/pic.jpg"},
        {"image": "images/pic3.jpg"},
        {"image": "images/pic2.jpg"},
        {"image": "images/pic6.jpg"},
        {"image": "images/pic8.jpg"},
        {"image": "images/pic5.jpg"},
        {"image": "images/favplace.jpg"},
        {"image": "images/pic9.jpg"},
        {"image": "images/pic13.jpg"},
        {"image": "images/pic12.jpg"},
        {"image": "images/pic10.jpg"},
        {"image": "images/pic20.jpg"},
        {"image": "images/pic14.jpg"},
        {"image": "images/pic16.png"},
        {"image": "images/pic11.jpg"},
        {"image": "images/pic17.jpg"},
        {"image": "images/pic15.jpg"},
        {"image": "images/pic22.jpg"},
        {"image": "images/pic18.jpg"},
        {"image": "images/pic24.png"},
        {"image": "images/pic19.jpg"},
        {"image": "images/pic23.jpg"},
    ],

    "reasons": [
    "You make me smile even on my worst days.",
    "You always know how to make me laugh.",
    "Your smile is my favorite sight.",
    "You make me feel loved without even trying.",
    "You listen to my endless stories.",
    "You make me feel safe and comfortable.",
    "You are my favorite kaaway.",

    "I love the way you laugh.",
    "I love your voice.",
    "I love your random corny jokes.",
    "I love your clingy side.",
    "I love how you tease me.",
    "I love the way you look at me.",
    "I love your hugs.",
    "I love your kisses.",
    "I love simply being around you.",

    "You never make me feel like I'm too much.",
    "You accept me even on my difficult days.",
    "You are patient with me.",
    "You try to understand me.",
    "You make time for me.",
    "You support my kaartehan in life.",
    "You make me feel appreciated.",
    "You respect my feelings.",
    "You make me feel important.",

    "You are the person I want to tell everything to.",
    "You are my favorite notification.",
    "You are the first person I want to share good news with.",
    "You make me miss you even after we just said goodbye.",
    "I love our late-night conversations.",
    "I love our random conversations.",
    "I love making memories with you.",
    "I love every moment we spend together.",

    "You make me feel lucky.",
    "You bring happiness into my life.",
    "You make my heart feel full.",
    "You give me butterflies.",
    "You make me feel beautiful.",
    "You make me feel understood.",
    "You make me feel at home.",

    "I admire your strength.",
    "I admire your kindness.",
    "I love your thoughtful side.",
    "I love how you care for the people you love.",
    "I love how you keep going even when things get hard.",
    "I love your imperfections.",
    "I love that you are simply you.",

    "You make even silence feel comfortable.",
    "Doing nothing with you is still fun.",
    "You make boring days memorable.",
    "You make me look forward to the future.",
    "I love imagining our future together.",
    "I love planning little things with you.",
    "I love growing alongside you.",
    "I love learning from you.",

    "You are worth every effort.",
    "You make me want to become a better person.",
    "You remind me that I am never alone.",
    "You give me reasons to smile.",
    "You make me feel special in your own way.",
    "You are someone I can count on.",
    "You make difficult days easier.",
    "You never fail to make me feel loved.",
    "You make my world brighter.",
    "You are one of the best things that happened to me.",

    "I love choosing you every day.",
    "I love being your girl.",
    "I love being part of your life.",
    "I love how we keep making things work.",
    "I love that we are creating our own story.",
    "I love every version of you.",
    "I love how you brought out the side of who i truly am when I'm with you.",
    "I love that I get to call you mine.",
    "I love you simply because you're you."

    ],

    "letter": [
        
        "Dear Jeylog!",
        "Who would've thought that someone I didn't even know back then would become such a big part of my life? You became my favorite person, my favorite kaaway, and someone I want to share so many more memories with. Out of all the people I could have met, I'm glad it was you.",
        "Thank you for being part of my life and for giving me memories I'll always cherish. I hope we never get tired of learning more about each other, making memories, and finding new reasons to fall in love. There are still so many things I want to experience with you, and I hope we get to do all of them together.",
        "I love you so much, baby. I don't know exactly what the future holds for us, but I hope that years from now, it will still be you beside me. The person I'll laugh with over the simplest things, annoy for no reason, argue with over little things, and run to whenever I need comfort. From strangers to friends, and from friends to what we are today, and I'm so happy that out of all the people in this world, somehow, our paths crossed.",
        "Happy Anniversary! I love you so much, my Jeylog. Here's to more memories and more years together.",
    ],
    "moodLetters": [
        {
            "title": "When you're happy",
            "icon": "☀",
            "letter": [
                "If you're reading this because you're happy, I hope you know how happy I am knowing that you're happy too. I wish I could see your smile right now, hear your laugh, and be there beside you to celebrate whatever made your day special.",
                "I hope you never run out of reasons to smile, love. Deserve mo lahat ng happiness sa mundo, and I hope I get to be part of the reasons why you feel that way. I want to celebrate your achievements, no matter how big or small they are. Kahit simpleng bagay lang na nagpasaya sa'yo, I want to hear about it. You can tell me your stories over and over again, and I promise I'll still love listening to them.",
                "I hope you never feel like you have to tone down your happiness around me. Be as excited as you want, laugh as loud as you can, and enjoy every little thing that makes you happy. I want to see you experience the things you've always wanted, reach your goals, and become the person you've always dreamed of being.",
                "Thank you for sharing your happiness with me and for letting me be part of your life. I hope we get to make more memories together, more random laughs, silly moments, unexpected galas, and simple days that we'll remember even after a long time.",
                "If I could wish for one thing, it would be to see you happy not just today but every day. And whenever something good happens to you, I hope I'm one of the first people you want to tell.",
                "Enjoy your happiness, my love. You deserve every bit of it. I'll always be proud of you, cheering for you, and celebrating with you, even in the smallest things.",
                "I love you so much. Keep that beautiful smile, okay, baby?"
            ],
            "signoff": "Always cheering for you,"
        },
        {
            "title": "When you're sad",
            "icon": "☾",
            "letter": [
                "If you're reading this because you're sad, I wish I could be there right now to hug you, hold your hand, and remind you that you're not alone. I know may mga araw talaga na mabigat lahat, na kahit hindi mo ma-explain kung anong nararamdaman mo, alam mong hindi ka okay. And that's completely fine, love.",
                "You don't always have to be strong. Hindi mo kailangang itago yung lungkot mo or piliting ngumiti just to make everyone think na okay ka. If you feel like crying, then cry. If you feel tired, take a rest. You don't have to figure everything out right away. Give yourself time to breathe and let things settle.",
                "I'm sorry if there are times na hindi ko agad napapansin kapag may problema ka pala or kapag may dinadala kang mabigat. Sometimes I may not know the right words to say, but I hope you know that I'm always willing to listen. You can tell me anything, kahit magulo pa yung thoughts mo or hindi mo alam kung paano sisimulan. You don't have to explain everything perfectly for me to understand that you're hurting.",
                "If the world feels too heavy, you can rest for a while. You don't have to carry everything alone. I'm here to listen, to comfort you, and to remind you that you're doing better than you think.",
                "Please don't ever think that you're a burden just because you're sad or having a difficult time. Your feelings will never be too much for me. Hindi mo kailangang maging masaya palagi para lang maging deserving of love. I want to be there for you even on the days when you don't feel like yourself.",
                "I hope you don't forget how much you've overcome. Look at how far you've come, love. I know things aren't always easy, but I'm proud of you for continuing even when things get difficult. Don't be too hard on yourself. You're allowed to rest, make mistakes, and have bad days.",
                "If I could, I would take away everything that makes you sad, but I know I can't always do that. What I can promise is that I'll do my best to be someone you can run to whenever life gets overwhelming. You can always find comfort in me, whether you need a hug, someone to listen, or simply someone who will stay beside you.",
                "I love you, my baby. Please remember that even on your saddest days, you are loved, appreciated, and important to me. Hindi man natin kayang ayusin lahat agad, we'll take things one step at a time. I'm here, always."
            ],
            "signoff": "Holding you close,"
        },
        {
            "title": "When you're angry",
            "icon": "☁",
            "letter": [
                "If you're reading this because you're angry, I hope you take a little time to breathe and calm yourself. Alam ko may mga araw talaga na parang lahat nakakainis, kahit yung maliliit na bagay. May times na sunod-sunod yung problema, nakakapagod lahat, and you just want to be left alone for a while.",
                "Love, it's okay to feel angry. Hindi mo kailangang pilitin yung sarili mong maging okay agad. You don't always have to pretend na walang problema or na kaya mong i-handle lahat. If something is bothering you, you can always tell me. You can rant about anything, kahit paulit-ulit pa yan or gaano man kaliit yung bagay na ikinagagalit mo. I'll listen, and I won't make you feel like your feelings are invalid.",
                "I know that sometimes I might not understand why you're angry, and I might not always know the right things to say or do. But please know that I want to understand you. I want to be there for you, even when you're upset. You can always tell me what's on your mind, kahit hindi mo pa alam kung paano mo ie-explain yung nararamdaman mo.",
                "I wish I could be there with you right now, yakapin ka nang mahigpit, and remind you na everything will be okay. If you need someone to listen, nandito lang ako. If you need some time alone, I'll understand that too. Hindi naman kailangang pag-usapan agad lahat. Take your time, love. I'll give you the space you need.",
                "Please don't let one bad day make you forget all the good things in your life. Pahinga ka muna if everything feels too much. Don't be too hard on yourself, okay? Hindi naman lahat ng bagay kailangang maayos agad, and you don't have to figure everything out in one day.",
                "I hope you know that you can always come to me, kahit hindi ka in a good mood, kahit iritable ka, or kahit wala ka sa sarili mo dahil sa dami ng iniisip mo. You don't have to be happy all the time just to feel loved by me.",
                "I love you in every mood, love. Hindi lang kapag masaya ka, sweet ka, or kapag everything is going well. I also want to be there during your bad days, your frustrating moments, and the days when you just don't feel like doing anything.",
                "So take a deep breath, my love. I hope whatever is bothering you gets better soon. And if today isn't a good day, that's okay. Tomorrow is another chance to feel better. Remember that you have me, and you don't have to go through everything alone. I love you always."
            ],
            "signoff": "Still choosing you,"
        },
    ],
    "sorryLetter": {
        "title": "A Sorry Letter",
        "letter": [
            "I want to say how truly sorry I am for all the times I've hurt you, whether it was through my words, actions, or the way I sometimes treated you. I'm sorry for the pain I've caused you, especially for the trauma you've experienced because of my actions. I know that some things aren't easy to forget, and I wish I could go back and change those moments.",
            "I'm sorry for making you experience things that you never deserved. I'm also sorry for all my katoyoan, sa mga times na ang hirap kong intindihin, sa pagiging moody ko, sa pagiging cold ko sometimes, and sa mga pagkakataong hindi ko maayos na naipapakita yung feelings ko. I'm sorry if there were moments when you just wanted my understanding and affection, but instead, I made you feel confused or unappreciated. I know I still have a lot to learn, especially when it comes to understanding your feelings and handling things more maturely.",
            "I never want you to feel unloved, unheard, or alone in this relationship. I want you to feel safe with me, to be comfortable expressing your feelings, and to never be afraid of telling me when something hurts you. I know that saying sorry won't automatically heal everything, so I want to show you through my actions that I'm willing to change and become better.",
            "Despite all my imperfections, I hope you never doubt how much you mean to me. Thank you for staying, for understanding me, for loving me even on days when I'm not the easiest person to deal with. I appreciate all the little things you do, even the ones you probably think I don't notice. I'm grateful that I get to experience love with you, and I'm grateful that we've made it this far together.",
            "As we celebrate this milestone in our relationship, I don't want to promise that I'll never make mistakes again because I know I'm still learning. But I promise to be more mindful, more understanding, and more careful with your heart. I want to love you better, not just through sweet words, but through the little things I do every day.",
            "I'm sorry for all the times I fell short of the love you deserve. Thank you for being part of my life and for giving me so many reasons to be happy. I hope we continue to grow, understand each other, and choose one another even on difficult days. I love you more than words can express, and I want to keep showing you that love in every way I can.",
        ],
        "signoff": "With a sincere heart,"
    },
    "signoff": "Forever yours,",
    "signer": "Chi",
}
# ===== END EDIT =====


def read_wishes():
    if not os.path.exists(WISHES_FILE):
        return []
    with open(WISHES_FILE, encoding="utf-8") as f:
        return json.load(f)


@app.get("/")
def home():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/config")
def get_config():
    return jsonify(CONFIG)


@app.get("/api/wishes")
def get_wishes():
    with lock:
        return jsonify(read_wishes())


@app.post("/api/wishes")
def add_wish():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()[:40] or "Someone who loves you"
    message = str(data.get("message", "")).strip()[:300]
    if not message:
        return jsonify({"error": "Please write a message first."}), 400
    wish = {"name": name, "message": message, "time": datetime.now().strftime("%b %d, %Y")}
    with lock:
        wishes = read_wishes()
        wishes.insert(0, wish)
        with open(WISHES_FILE, "w", encoding="utf-8") as f:
            json.dump(wishes[:100], f, ensure_ascii=False, indent=2)
    return jsonify(wish), 201


if __name__ == "__main__":
    app.run(debug=True)
