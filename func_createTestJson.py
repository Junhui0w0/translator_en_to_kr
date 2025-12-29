import os
import json

# 테스트용 데이터 (총 50개: 키워드 10개 + 문장 40개)
test_data = {
    # --- [1] 키워드 (10개) ---
    "item.testmod.super_sword": "Ultima Weapon",
    "block.testmod.magic_stone": "Mystic Rune Block",
    "entity.testmod.boss": "Dark Guardian",
    "gui.button.save": "Save",
    "gui.button.cancel": "Cancel",
    "menu.options.graphics": "Graphics Settings",
    "enchantment.testmod.freeze": "Frostbite",
    "effect.testmod.poison": "Deadly Poison",
    "itemGroup.tab_test": "RPG Items",
    "key.categories.movement": "Movement",

    # --- [2] 짧은 문장 & 시스템 메시지 (20개) ---
    "msg.testmod.welcome": "Welcome to the server!",
    "msg.testmod.error": "&cError: &fAn unknown error occurred.",
    "msg.testmod.warning": "&eWarning: &fYour inventory is full.",
    "msg.testmod.sleep": "You can only sleep at night or during thunderstorms.",
    "msg.testmod.quest_start": "&lNew Quest Started: &rFind the lost relic.",
    "msg.testmod.quest_complete": "&aQuest Completed!",
    "msg.testmod.level_up": "&bLevel Up! &fYou are now level 50.",
    "msg.testmod.cooldown": "This ability is on cooldown.",
    "msg.testmod.mana_low": "Not enough mana to cast this spell.",
    "msg.testmod.save_success": "Game saved successfully.",
    "msg.testmod.connect": "Connected to the server.",
    "msg.testmod.disconnect": "Disconnected from the server.",
    "msg.testmod.death": "You died!",
    "msg.testmod.respawn": "Press button to respawn.",
    "msg.testmod.item_drop": "You dropped an item.",
    "msg.testmod.crafting": "Crafting...",
    "msg.testmod.smelting": "Smelting...",
    "msg.testmod.upgrading": "Upgrading gear...",
    "msg.testmod.success": "Operation successful.",
    "msg.testmod.failed": "Operation failed.",

    # --- [3] 긴 문장 & Lore (20개) ---
    "lore.testmod.sword_desc": "A legendary blade forged in the fires of the ancient volcano. It glows with immense power.",
    "lore.testmod.shield_desc": "This shield has withstood the blows of giants and dragons alike. It is practically indestructible.",
    "lore.testmod.potion_desc": "Drink this to regain your health instantly. It tastes like strawberries and magic.",
    "lore.testmod.book_intro": "Long ago, the world was ruled by three great wizards who controlled the elements.",
    "lore.testmod.book_page1": "The first wizard commanded the fire, burning everything in his path to ash.",
    "lore.testmod.book_page2": "The second wizard controlled the water, flooding the lands and creating the great oceans.",
    "lore.testmod.book_page3": "The third wizard mastered the wind, creating storms that could tear down mountains.",
    "dialogue.testmod.villager_hello": "Hello there, traveler! Would you be interested in trading some emeralds?",
    "dialogue.testmod.villager_quest": "I have a problem with zombies in my basement. Can you help me clear them out?",
    "dialogue.testmod.guard_halt": "Halt! None shall pass without the proper identification papers.",
    "dialogue.testmod.king_greet": "Welcome to my kingdom. We have been expecting you, chosen one.",
    "desc.testmod.skill_fireball": "Launches a massive ball of fire that explodes on impact, dealing area damage.",
    "desc.testmod.skill_heal": "Restores a portion of your health and removes all negative status effects.",
    "desc.testmod.skill_teleport": "Instantly teleports you to a location you are looking at within 50 meters.",
    "desc.testmod.biome_forest": "A dense forest filled with ancient trees and magical creatures. Watch your step.",
    "desc.testmod.biome_desert": "A scorching hot desert where water is scarce and sandstorms are frequent.",
    "desc.testmod.dungeon_enter": "You feel a chill run down your spine as you enter the dark, damp dungeon.",
    "desc.testmod.boss_spawn": "The ground shakes as the massive beast emerges from the shadows!",
    "desc.testmod.ending_good": "And so, the hero saved the world and peace returned to the land.",
    "desc.testmod.ending_bad": "However, the darkness was too strong, and the world fell into eternal shadow."
}

def create_test_environment():
    # 1. 폴더 구조 생성 (모드팩 구조 흉내)
    # test_input/assets/testmod/lang/en_us.json 형태로 만듦
    base_dir = "test_input"
    mod_id = "testmod"
    lang_dir = os.path.join(base_dir, "assets", mod_id, "lang")
    
    os.makedirs(lang_dir, exist_ok=True)
    
    # 2. JSON 파일 쓰기
    file_path = os.path.join(lang_dir, "en_us.json")
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(test_data, f, indent=4)
        
    print(f"✅ 테스트 데이터 생성 완료!")
    print(f"   위치: {os.path.abspath(file_path)}")
    print(f"   총 항목 수: {len(test_data)}개")
    print("\n[사용법]")
    print(f"offline_main.py의 target_directory를 아래 경로로 설정하세요:")
    print(f'target_directory = r"{os.path.abspath(base_dir)}"')

if __name__ == "__main__":
    create_test_environment()