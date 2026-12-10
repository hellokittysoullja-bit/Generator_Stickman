"""Рилс 193 (тест формата «3D-игра», владелец 10.12 прислал образец): картинки сцен. Стиль — кадры образца (ref/),
Дима и кот — по первому пробному кадру img/b_shock.png. python3 videos/193_3d_otchet/gen_images.py [имя ...]"""
import base64
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import env  # noqa: E402
env.load_env()
import llm_gateway  # noqa: E402

STYLE = ("Render in the exact visual style of the first two reference images: a 3D video game cutscene of the 2000s-2010s, "
         "realistic but slightly uncanny game characters with photo-textured faces, simple low-detail hands and clothes, "
         "soft game-engine lighting, slightly plastic skin, like an old open-world game. Vertical 9:16 frame. No text, no "
         "letters, no numbers, no logos anywhere: every screen, paper and surface is clean.")
HERO = ("The young man is the same character as in the third reference image: about 22, messy dark brown hair, mustard-yellow "
        "hoodie, dark blue jeans. The black cat is the same cat as in the third reference image: black fluffy cat, big green "
        "eyes, small orange stripes on the cheeks, a small flame on the tip of its curled tail.")
BOSS = "a strict woman of about 45 with a short dark bob haircut and glasses, in a grey business jacket"
SHOTS = {
    "a_boss": f"Medium close-up of {BOSS}, sitting in a modern office in front of a webcam, leaning toward the camera, one "
              "eyebrow raised, impatient strict look, pointing at her wristwatch.",
    "a_boss_wow": f"Medium close-up of {BOSS} in the same modern office, eyes wide, mouth open in amazed surprise, both hands "
                  "raised, a small unwilling smile.",
    "b_grin": "The young man sits at his desk in a small evening apartment room, facing the laptop webcam, a huge fake confident "
              "grin, giving a thumbs up, sweat drop on his temple; the cat sits on the desk beside the laptop looking at him "
              "with a flat unimpressed stare.",
    "c_screen": "Over-the-shoulder shot from behind the young man and the cat: the open laptop shows a completely blank white "
                "document window with an empty page; the cat leans toward the screen, the young man's hand frozen above the keys.",
    "d_floor": "The young man lies flat on his back on the carpet of his apartment room, arms spread, staring at the ceiling "
               "dreamily; the cat sits on his chest looking down at his face with a judging look. Top-down camera.",
    "e_mug": "The young man in his small kitchen polishes one single coffee mug with a towel very carefully and proudly, "
             "holding it up to the light; the cat sits on the counter next to the sink, staring at him, unimpressed.",
    "f_wall": "The young man stands in front of his room wall completely covered with dozens of colorful blank sticky notes "
              "connected with red strings like a detective board, he holds more notes in both hands, eyes wide and manic; "
              "the cat sits on a chair holding its head with a paw.",
    "g_pens": "The young man sits at his desk sorting colored pens into neat rows by color with total concentration; the "
              "cat on the desk points its paw at a round wall clock behind him, alarmed.",
    "h_doom": "The young man sits on the floor against his bed clutching his head with both hands in panic, mouth open in a "
              "scream; the cat beside him covers its own face with one paw (facepalm).",
    "i_paw": "Close-up on the desk: the black cat presses one key of the laptop keyboard with its paw, looking up at the "
             "young man; the young man's surprised face is visible behind, leaning in.",
    "j_type": "The young man types fast on the laptop at his desk, focused and determined, the screen lights his face, "
              "papers flying a little; the cat sits next to the laptop proudly, chest out, tail flame bright.",
    "k_send": "The young man leans back in his chair at the desk with arms up in victory and a huge relieved smile; the cat "
              "on the desk raises its paw for a high five with him.",
    "l_cat": "Close-up of the black cat sitting on the desk next to the laptop, looking straight into the camera with a warm "
             "friendly smile, one paw slightly raised as if waving; the young man is blurred in the background, smiling.",
}


def du(p):
    ext = "jpeg" if p.endswith("jpg") else "png"
    return f"data:image/{ext};base64," + base64.b64encode(open(p, "rb").read()).decode()


def one(gw, name):
    out = os.path.join(HERE, "img", name + ".png")
    if os.path.exists(out):
        return name, 0
    refs = [os.path.join(HERE, "ref", "style1.jpg"), os.path.join(HERE, "ref", "style2.jpg")]
    text = SHOTS[name]
    if not name.startswith("a_"):
        refs.append(os.path.join(HERE, "img", "b_shock.png"))
        text += " " + HERO
    imgs, cost = gw.image("cx/gpt-image-2.5", text + " " + STYLE, "1024x1536", "medium", images=[du(r) for r in refs])
    open(out, "wb").write(imgs[0])
    return name, cost


if __name__ == "__main__":
    gw = llm_gateway.Gateway()
    names = sys.argv[1:] or list(SHOTS)
    with ThreadPoolExecutor(4) as ex:
        for n, c in ex.map(lambda n: one(gw, n), names):
            print(n, c, flush=True)
