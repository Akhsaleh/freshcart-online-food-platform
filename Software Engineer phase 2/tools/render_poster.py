"""Render print-ready A1 PDF and high-res PNG preview of the FreshCart Project Poster via headless Chrome."""

from __future__ import annotations

import os
import subprocess

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
POSTER_DIR = r"c:\Users\PC\Desktop\ECU\Software Engineering_\Project\Software Engineer phase 2\09_Project_Poster_Bonus"
HTML_PATH = os.path.join(POSTER_DIR, "poster_source.html")
OUT_PDF = os.path.join(POSTER_DIR, "Project_Poster_Print_Ready.pdf")
OUT_PNG = os.path.join(POSTER_DIR, "Project_Poster_Preview.png")


def render_poster() -> None:
    file_url = "file:///" + HTML_PATH.replace(os.sep, "/")

    # 1. Print-ready A1 PDF (594mm x 841mm via @page rule in poster_source.html)
    subprocess.run(
        [
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={OUT_PDF}",
            file_url,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 2. High-res PNG preview for instant digital viewing
    subprocess.run(
        [
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=1680,2376",
            "--force-device-scale-factor=1.5",
            f"--screenshot={OUT_PNG}",
            file_url,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"POSTER_RENDERED_OK -> {OUT_PDF} & {OUT_PNG}")


if __name__ == "__main__":
    render_poster()
