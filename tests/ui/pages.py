"""Page Object for the Slot Lab game page: locators and actions live here, tests stay readable."""
from playwright.sync_api import Page, expect


class SlotPage:
    def __init__(self, page: Page):
        self.page = page
        self.balance = page.get_by_test_id("balance")
        self.last_win = page.get_by_test_id("last-win")
        self.bet = page.get_by_test_id("bet")
        self.bet_plus = page.get_by_test_id("bet-plus")
        self.bet_minus = page.get_by_test_id("bet-minus")
        self.spin_button = page.get_by_test_id("spin-button")
        self.message = page.get_by_test_id("message")
        self.reels = page.get_by_test_id("reels")  # a <canvas>: you can't read the symbols from the DOM

    def open(self, debug: bool = True):
        # A fresh browser context per test = empty localStorage = new player with 100.00
        self.page.goto("/?debug=1" if debug else "/")
        expect(self.balance).not_to_have_text("—")  # wait until the session has loaded

    def force_next(self, outcome: str):
        """Use the game's test hook, the way real teams automate canvas games."""
        self.page.evaluate("(o) => window.slotLab.forceNext(o)", outcome)

    def spin(self):
        self.spin_button.click()
        expect(self.spin_button).to_have_text("SPIN", timeout=5000)  # wait for the spin to finish

    def game_state(self) -> dict:
        return self.page.evaluate("() => window.slotLab.state")
