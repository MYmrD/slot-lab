"""UI tests with Playwright.

Run:            pytest tests/ui -v
Watch it:       pytest tests/ui -v --headed --slowmo 400
Phone size:     pytest tests/ui -v --device "Pixel 7"
Debug a test:   $env:PWDEBUG=1; pytest tests/ui -k first_load
"""
import pytest
from playwright.sync_api import Page, expect

from tests.ui.pages import SlotPage


# ---------------------------------------------------------------- the basics

def test_first_load_shows_100(page: Page):
    game = SlotPage(page)
    game.open()
    expect(game.balance).to_have_text("100.00")
    expect(game.bet).to_have_text("1.00")


def test_bet_buttons_change_the_bet(page: Page):
    game = SlotPage(page)
    game.open()
    game.bet_plus.click()
    game.bet_plus.click()
    expect(game.bet).to_have_text("1.20")
    game.bet_minus.click()
    expect(game.bet).to_have_text("1.10")


def test_losing_spin_updates_balance(page: Page):
    game = SlotPage(page)
    game.open()
    game.force_next("LEMON,BELL,STAR")
    game.spin()
    expect(game.balance).to_have_text("99.00")
    expect(game.last_win).to_have_text("0.00")
    # The canvas can't be read with locators, but the game's test hook can:
    assert game.game_state()["reels"] == ["LEMON", "BELL", "STAR"]


def test_spin_request_is_sent_with_the_shown_bet(page: Page):
    game = SlotPage(page)
    game.open()
    game.bet_plus.click()  # 1.10
    with page.expect_request("**/api/spin") as req_info:
        game.spin_button.click()
    assert req_info.value.post_data_json["bet"] == 1.10


# ---------------------------------------------------------------- wins, limits, layout and saved bets

def test_winning_spin_shows_win_message(page: Page):
    # Force "CHERRY,CHERRY,CHERRY" with bet 1.00 -> spec says win 5.00.
    # Check last-win, balance (105.00 - 1.00 = 104.00) and the message text.
    game = SlotPage(page)
    game.open()
    expect(game.bet).to_have_text("1.00")
    game.force_next("CHERRY,CHERRY,CHERRY")
    game.spin()
    expect(game.balance).to_have_text("104.00")
    expect(game.last_win).to_have_text("5.00")
    expect(game.message).to_have_text("🎉 You won 5.00 EUR!")
    

@pytest.mark.seeded_bug("B6")
def test_cannot_raise_bet_above_max(page: Page):
    # Spec: max bet 10.00. Click bet-plus 100 times, then read the bet.
    game = SlotPage(page)
    game.open()
    for _ in range(100):  # repeat the indented line 100 times
        game.bet_plus.click()
    expect(game.bet).to_have_text("10.00")


def test_screenshot_of_idle_state(page: Page):
    # Save a screenshot as evidence: page.screenshot(path="test-results/idle.png")
    game = SlotPage(page)
    game.open()
    page.screenshot(path="test-results/idle.png")


def test_layout_on_small_phone(page: Page):
    # page.set_viewport_size({"width": 360, "height": 640})
    # Is the spin button still visible and clickable? expect(...).to_be_in_viewport()
    game = SlotPage(page)
    page.set_viewport_size({"width": 360, "height": 640})
    game.open()
    expect(game.spin_button).to_be_in_viewport(ratio=1)
    page.screenshot(path="test-results/smallPhoneLayout.png")
    game.spin()
    page.screenshot(path="test-results/smallPhoneLayout_afterSpin.png")
    

@pytest.mark.seeded_bug("B7")
@pytest.mark.parametrize("saved_bet", ["abc", "", "-5", "0", "777", "7.777"])
def test_invalid_saved_bet_falls_back_to_default(page: Page, saved_bet):
    # BUG-004: a broken value in Local Storage must not reach the player
    page.add_init_script(f"localStorage.setItem('slotlab.bet', '{saved_bet}')")
    game = SlotPage(page)
    game.open()
    expect(game.bet).to_have_text("1.00")
    
