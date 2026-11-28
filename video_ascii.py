import os

print(os.getcwd())
print(os.listdir())
print(os.path.exists("video.mp4"))
import cv2
import numpy as np
import subprocess
import tempfile
import os

from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg


# Caractères du plus sombre au plus lumineux
ASCII_CHARS = " .'`^\",:;Il!i~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"


def charger_police():
    """Charge une police monospace."""

    polices = [
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/cour.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
    ]

    for chemin in polices:
        if os.path.exists(chemin):
            return ImageFont.truetype(chemin, 14)

    return ImageFont.load_default()


def convertir_image(image, largeur, couleur, font,
                    cell_width, cell_height):

    hauteur_originale, largeur_originale = image.shape[:2]

    # Calcul des dimensions ASCII
    hauteur = int(
        largeur * hauteur_originale / largeur_originale
        * cell_width / cell_height
    )

    hauteur = max(1, hauteur)

    # Redimensionnement de l'image
    petite_image = cv2.resize(
        image,
        (largeur, hauteur),
        interpolation=cv2.INTER_AREA
    )

    gris = cv2.cvtColor(
        petite_image,
        cv2.COLOR_BGR2GRAY
    )

    # Création de l'image ASCII
    resultat = Image.new(
        "RGB",
        (largeur * cell_width, hauteur * cell_height),
        (0, 0, 0)
    )

    dessin = ImageDraw.Draw(resultat)

    nombre = len(ASCII_CHARS)

    for y in range(hauteur):
        for x in range(largeur):

            luminosite = int(gris[y, x])

            indice = int(
                luminosite * (nombre - 1) / 255
            )

            caractere = ASCII_CHARS[indice]

            # Conservation des couleurs
            if couleur:
                b, g, r = petite_image[y, x]
                couleur_texte = (int(r), int(g), int(b))
            else:
                couleur_texte = (255, 255, 255)

            position = (
                x * cell_width,
                y * cell_height
            )

            dessin.text(
                position,
                caractere,
                font=font,
                fill=couleur_texte
            )

    return cv2.cvtColor(
        np.array(resultat),
        cv2.COLOR_RGB2BGR
    )


def convertir_video(entree, sortie, largeur=180, couleur=True):

    capture = cv2.VideoCapture(entree)

    if not capture.isOpened():
        print("Impossible d'ouvrir la vidéo.")
        return

    fps = capture.get(cv2.CAP_PROP_FPS)

    nombre_images = int(
        capture.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    largeur_originale = int(
        capture.get(cv2.CAP_PROP_FRAME_WIDTH)
    )

    hauteur_originale = int(
        capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
    )

    print("Résolution :", largeur_originale, "x", hauteur_originale)
    print("FPS :", fps)
    print("Images :", nombre_images)

    font = charger_police()

    bbox = font.getbbox("M")

    cell_width = max(1, bbox[2] - bbox[0])
    cell_height = max(1, bbox[3] - bbox[1])

    hauteur_ascii = max(
        1,
        int(
            largeur
            * hauteur_originale / largeur_originale
            * cell_width / cell_height
        )
    )

    largeur_video = largeur * cell_width
    hauteur_video = hauteur_ascii * cell_height

    fichier_temp = tempfile.NamedTemporaryFile(
        suffix=".mp4",
        delete=False
    )

    chemin_temp = fichier_temp.name
    fichier_temp.close()

    codec = cv2.VideoWriter_fourcc(*"mp4v")

    video = cv2.VideoWriter(
        chemin_temp,
        codec,
        fps,
        (largeur_video, hauteur_video)
    )

    if not video.isOpened():
        print("Erreur de création vidéo.")
        capture.release()
        os.remove(chemin_temp)
        return

    compteur = 0

    print("\nConversion en cours...")

    try:
        while True:

            succes, image = capture.read()

            if not succes:
                break

            image_ascii = convertir_image(
                image,
                largeur,
                couleur,
                font,
                cell_width,
                cell_height
            )

            video.write(image_ascii)

            compteur += 1

            if compteur % 10 == 0:
                progression = compteur / max(1, nombre_images) * 100

                print(
                    "\rProgression : {:.1f}%".format(progression),
                    end=""
                )

    finally:
        capture.release()
        video.release()

    print("\nConversion des images terminée.")

    # Ajout du son avec FFmpeg
    print("Ajout du son...")

    try:

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

        commande = [
            ffmpeg,
            "-y",
            "-i", chemin_temp,
            "-i", entree,
            "-map", "0:v:0",
            "-map", "1:a?",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-movflags", "+faststart",
            sortie
        ]

        resultat = subprocess.run(
            commande,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True
        )

        if resultat.returncode == 0:
            os.remove(chemin_temp)
            print("Son ajouté !")
        else:
            print("Erreur FFmpeg :")
            print(resultat.stderr[-1500:])
            print("Vidéo sans son :", chemin_temp)

    except Exception as erreur:

        print("Erreur :", erreur)
        print("Vidéo temporaire :", chemin_temp)

    print("\nConversion terminée !")
    print("Résultat :", sortie)


if __name__ == "__main__":

    entree = "video.mp4"
    sortie = "resultat.mp4"

    convertir_video(
        entree,
        sortie,
        largeur=180,
        couleur=True
    )
import os

print("Dossier actuel :", os.getcwd())
print("Fichiers présents :", os.listdir())

entree = "video.mp4"

print("Vidéo trouvée :", os.path.exists(entree))

capture = cv2.VideoCapture(entree)

print("Vidéo ouverte :", capture.isOpened())

capture.release()