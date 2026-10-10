import json
import time

import data
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def retrieve_phone_code(driver, timeout: int = 10) -> str | None:
    """Devuelve el código SMS interceptando las respuestas de red de Chrome.

    driver.get_log("performance") vacía el búfer en cada llamada, así que los
    requestId que coinciden se guardan en una lista y se reintentan hasta que
    el cuerpo de la respuesta esté disponible.
    """
    pending_request_ids = []
    deadline = time.time() + timeout

    while time.time() < deadline:
        for entry in driver.get_log("performance"):
            try:
                message = json.loads(entry["message"])["message"]
            except (KeyError, ValueError):
                continue

            if message.get("method") != "Network.responseReceived":
                continue

            params = message.get("params", {})
            url = params.get("response", {}).get("url", "")
            request_id = params.get("requestId")
            if "api/v1/number" in url and request_id not in pending_request_ids:
                pending_request_ids.append(request_id)

        for request_id in reversed(pending_request_ids):
            try:
                body = driver.execute_cdp_cmd(
                    "Network.getResponseBody", {"requestId": request_id}
                )
            except Exception:
                continue

            code = "".join(character for character in body.get("body", "") if character.isdigit())
            if code:
                return code

        time.sleep(0.5)

    return None


class UrbanRoutesPage:
    # Ruta
    from_field = (By.ID, "from")
    to_field = (By.ID, "to")
    request_taxi_button = (By.CSS_SELECTOR, ".button.round")

    # Tarifa
    comfort_icon = (By.XPATH, '//div[@class="tcard-title" and text()="Comfort"]')
    active_tariff_title = (By.CSS_SELECTOR, ".tcard.active .tcard-title")

    # Teléfono
    phone_number_button = (By.CLASS_NAME, "np-button")
    phone_input_field = (By.ID, "phone")
    next_phone_button = (By.XPATH, "//button[contains(text(), 'Siguiente')]")
    phone_code_field = (By.ID, "code")
    confirm_phone_button = (By.XPATH, "//button[contains(text(), 'Confirmar')]")
    phone_number_text = (By.CLASS_NAME, "np-text")

    # Tarjeta
    payment_method_button = (By.CLASS_NAME, "pp-button")
    add_card_button = (By.XPATH, "//div[contains(text(), 'Agregar tarjeta')]")
    card_number_field = (By.ID, "number")
    card_cvv_field = (By.XPATH, "//input[@id='code' and @class='card-input']")
    link_card_button = (By.CSS_SELECTOR, ".pp-buttons button[type='submit']")
    close_payment_modal_button = (
        By.CSS_SELECTOR,
        ".payment-picker.open .close-button.section-close",
    )
    payment_method_text = (By.CLASS_NAME, "pp-value-text")

    # Extras
    comment_field = (By.ID, "comment")
    blanket_and_tissues_switch = (By.XPATH, "//span[@class='slider round']")
    blanket_and_tissues_input = (By.CSS_SELECTOR, ".switch-input")
    ice_cream_plus_button = (
        By.XPATH,
        "//div[contains(text(), 'Helado')]/..//div[@class='counter-plus']",
    )
    ice_cream_counter = (
        By.XPATH,
        "//div[contains(text(), 'Helado')]/..//div[@class='counter-value']",
    )

    # Pedido
    order_taxi_button = (By.CLASS_NAME, "smart-button")
    driver_search_modal = (By.CLASS_NAME, "order-body")
    driver_info_section = (By.CSS_SELECTOR, ".order-btn-group")

    def __init__(self, driver):
        self.driver = driver

    def _wait_visible(self, locator, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def _wait_present(self, locator, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located(locator)
        )

    def _wait_clickable(self, locator, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(locator)
        )

    # --- Ruta ---
    def set_route(self, from_address, to_address):
        self._wait_visible(self.from_field).send_keys(from_address)
        self._wait_visible(self.to_field).send_keys(to_address)

    def get_from(self):
        return self._wait_visible(self.from_field).get_property("value")

    def get_to(self):
        return self._wait_visible(self.to_field).get_property("value")

    def click_request_taxi_button(self):
        self._wait_clickable(self.request_taxi_button).click()

    # --- Tarifa ---
    def click_comfort_icon(self):
        self._wait_clickable(self.comfort_icon).click()

    def get_comfort_tariff_title(self):
        return self._wait_visible(self.active_tariff_title).text

    # --- Teléfono ---
    def fill_phone_number(self, phone):
        self._wait_clickable(self.phone_number_button).click()
        self._wait_visible(self.phone_input_field).send_keys(phone)
        self._wait_clickable(self.next_phone_button).click()

    def enter_phone_code(self, code):
        self._wait_visible(self.phone_code_field).send_keys(code)
        self._wait_clickable(self.confirm_phone_button).click()

    def get_phone_number_text(self):
        return self._wait_visible(self.phone_number_text).text

    # --- Tarjeta ---
    def add_credit_card(self, card_number, cvv):
        self._wait_clickable(self.payment_method_button).click()
        self._wait_clickable(self.add_card_button).click()

        self._wait_visible(self.card_number_field).send_keys(card_number)

        cvv_element = self._wait_visible(self.card_cvv_field)
        cvv_element.send_keys(cvv)
        cvv_element.send_keys(Keys.TAB)  # quita el foco para habilitar "Enlazar"

        self._wait_clickable(self.link_card_button).click()
        self._wait_clickable(self.close_payment_modal_button).click()

    def get_payment_method_text(self):
        return self._wait_visible(self.payment_method_text).text

    # --- Extras ---
    def write_comment(self, message):
        self._wait_visible(self.comment_field).send_keys(message)

    def get_comment(self):
        return self._wait_visible(self.comment_field).get_property("value")

    def order_blanket_and_tissues(self):
        self._wait_clickable(self.blanket_and_tissues_switch).click()

    def is_blanket_and_tissues_selected(self):
        return self._wait_present(self.blanket_and_tissues_input).get_property(
            "checked"
        )

    def add_ice_creams(self, quantity=2):
        ice_cream_plus_element = self._wait_clickable(self.ice_cream_plus_button)
        for _ in range(quantity):
            ice_cream_plus_element.click()

    def get_ice_cream_count(self):
        return self._wait_visible(self.ice_cream_counter).text

    # --- Pedido ---
    def click_order_taxi(self):
        self._wait_clickable(self.order_taxi_button).click()

    def is_driver_search_modal_displayed(self):
        return self._wait_visible(self.driver_search_modal, timeout=15).is_displayed()

    def is_driver_info_displayed(self):
        return self._wait_visible(self.driver_info_section, timeout=60).is_displayed()


class TestUrbanRoutes:

    def setup_method(self):
        options = Options()
        options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
        self.driver = webdriver.Chrome(options=options)
        self.driver.maximize_window()
        self.driver.get(data.urban_routes_url)
        self.routes_page = UrbanRoutesPage(self.driver)

    # --- Pasos reutilizables (no empiezan con "test_", pytest no los ejecuta) ---
    def _select_comfort(self):
        self.routes_page.set_route(data.address_from, data.address_to)
        self.routes_page.click_request_taxi_button()
        self.routes_page.click_comfort_icon()

    def _confirm_phone(self):
        self.routes_page.fill_phone_number(data.phone_number)
        code = retrieve_phone_code(self.driver)
        assert code is not None, "No se pudo interceptar el código SMS."
        self.routes_page.enter_phone_code(code)

    def _order_taxi(self):
        self._select_comfort()
        self._confirm_phone()
        self.routes_page.add_credit_card(data.card_number, data.card_code)
        self.routes_page.write_comment(data.message_for_driver)
        self.routes_page.click_order_taxi()

    # --- Pruebas ---
    def test_1_set_route(self):
        self.routes_page.set_route(data.address_from, data.address_to)
        assert self.routes_page.get_from() == data.address_from
        assert self.routes_page.get_to() == data.address_to

    def test_2_select_comfort_tariff(self):
        self._select_comfort()
        assert self.routes_page.get_comfort_tariff_title() == "Comfort"

    def test_3_fill_phone_number(self):
        self._select_comfort()
        self._confirm_phone()
        assert self.routes_page.get_phone_number_text() == data.phone_number

    def test_4_add_credit_card(self):
        self._select_comfort()
        self.routes_page.add_credit_card(data.card_number, data.card_code)
        assert self.routes_page.get_payment_method_text() == "Tarjeta"

    def test_5_write_comment_for_driver(self):
        self._select_comfort()
        self.routes_page.write_comment(data.message_for_driver)
        assert self.routes_page.get_comment() == data.message_for_driver

    def test_6_order_blanket_and_tissues(self):
        self._select_comfort()
        self.routes_page.order_blanket_and_tissues()
        assert self.routes_page.is_blanket_and_tissues_selected() is True

    def test_7_order_two_ice_creams(self):
        self._select_comfort()
        self.routes_page.add_ice_creams(2)
        assert self.routes_page.get_ice_cream_count() == "2"

    def test_8_driver_search_modal_appears(self):
        self._order_taxi()
        assert self.routes_page.is_driver_search_modal_displayed()

    def test_9_driver_info_appears(self):
        self._order_taxi()
        assert self.routes_page.is_driver_info_displayed()

    def teardown_method(self):
        self.driver.quit()