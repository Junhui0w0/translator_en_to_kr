import os
import json
import random

def generate_1000_lines():
    data = {}
    
    # --- [1] 단어 재료 (랜덤 조합용) ---
    adjectives = ["Ancient", "Broken", "Shiny", "Cursed", "Legendary", "Rusty", "Glowing", "Divine", "Dark", "Infinite"]
    nouns = ["Sword", "Shield", "Potion", "Ring", "Amulet", "Helmet", "Crystal", "Machine", "Battery", "Generator"]
    verbs = ["destroys", "creates", "heals", "charges", "explodes", "teleports", "summons", "upgrades", "fixes", "consumes"]
    targets = ["the enemy", "the world", "your health", "energy", "mana", "items", "blocks", "the soul", "everything", "nothing"]
    
    # --- [2] 아이템 이름 생성 (300개) ---
    for i in range(1, 301):
        key = f"item.testmod.item_{i:03d}"
        adj = random.choice(adjectives)
        noun = random.choice(nouns)
        # 예: "Ancient Sword", "Dark Battery"
        data[key] = f"{adj} {noun}"

    # --- [3] 짧은 메시지 생성 (300개) ---
    for i in range(1, 301):
        key = f"msg.testmod.info_{i:03d}"
        verb = random.choice(verbs)
        noun = random.choice(nouns)
        # 예: "Press Shift to fixes Machine.", "Warning: Generator explodes!"
        templates = [
            f"Press Shift to {verb} {noun}.",
            f"Warning: {noun} {verb}!",
            f"Success: {noun} was {verb}d.",
            f"Error: Cannot {verb} {noun}."
        ]
        data[key] = random.choice(templates)

    # --- [4] 긴 설명(Lore) 생성 (400개) ---
    # 번역기 부하 테스트용
    for i in range(1, 401):
        key = f"lore.testmod.desc_{i:03d}"
        adj = random.choice(adjectives)
        noun = random.choice(nouns)
        verb = random.choice(verbs)
        target = random.choice(targets)
        
        # 예: "This Ancient Sword destroys everything. It is very dangerous."
        value = f"This {adj} {noun} {verb} {target}. It allows you to become the master of {random.choice(nouns)}s."
        data[key] = value

    # --- [5] 파일 저장 ---
    base_dir = "test_1000_input"
    lang_dir = os.path.join(base_dir, "assets", "testmod_1k", "lang")
    os.makedirs(lang_dir, exist_ok=True)
    
    file_path = os.path.join(lang_dir, "en_us.json")
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
        
    print(f"✅ 데이터 생성 완료!")
    print(f"   위치: {os.path.abspath(file_path)}")
    print(f"   생성된 문장 수: {len(data)}개")
    print(f"\n[사용법]")
    print(f"offline_main.py의 target_directory를 아래로 수정하세요:")
    print(f'target_directory = r"{os.path.abspath(base_dir)}"')

if __name__ == "__main__":
    generate_1000_lines()