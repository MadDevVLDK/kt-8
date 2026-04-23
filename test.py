import pytest
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from PIL import Image, ImageChops
import imagehash

os.makedirs("baselines", exist_ok=True)
os.makedirs("diffs", exist_ok=True)
@pytest.fixture
def browser():
    opts = Options()
    opts.add_argument("--headless")
    driver = webdriver.Firefox(options=opts)
    driver.set_window_size(1920,1080)
    yield driver
    driver.quit()
def test_google_ui(browser):
    browser.get("https://www.python.org/doc/")
    WebDriverWait(browser, 15).until(lambda d: d.execute_script("return document.readyState") == "complete")
    base = "baselines/google.png"
    curr = "diffs/google_current.png"
    diff = "diffs/google_diff.png"

    browser.get_screenshot_as_file(base)

    browser.find_element(By.LINK_TEXT, "FAQ").click()
    WebDriverWait(browser, 15).until(lambda d: d.execute_script("return document.readyState") == "complete")

    browser.get_screenshot_as_file(curr)

    if not os.path.exists(base):
        os.replace(curr, base)
        pytest.skip('эталон готов')

    img_1 = Image.open(base).convert("RGB")
    img_2 = Image.open(curr).convert("RGB")
    h1 = imagehash.phash(img_1)
    h2 = imagehash.phash(img_2)
    if (h1 - h2) > 5:
        diff_img = ImageChops.difference(img_1, img_2)
        diff_img.save(diff)
        assert False, f'что-то не так {diff}'