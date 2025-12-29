import re
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

# --- [설정] Meta(Facebook)의 NLLB 모델 ---
# 성능과 속도의 균형이 좋은 600M 모델 사용
MODEL_NAME = "facebook/nllb-200-distilled-600M"

# 전역 변수
tokenizer = None
model = None

def load_model():
    global tokenizer, model
    if model is None:
        print(f"⏳ [초기화] 고성능 AI 모델({MODEL_NAME}) 로드 중... (첫 실행 시 다운로드 됨)")
        try:
            # 1. 토크나이저 로드 (출발 언어: 영어 설정)
            tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, src_lang="eng_Latn")
            
            # 2. 모델 로드
            model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
            print("✅ 모델 로드 완료! 고품질 번역 준비 끝.")
            
        except OSError:
            print(f"❌ 오류: 모델 '{MODEL_NAME}'을 다운로드할 수 없습니다.")
            print("   -> 해결책: 인터넷 연결 확인 및 'pip install transformers torch sentencepiece' 재설치")
            exit()
        except Exception as e:
            print(f"❌ 모델 로드 중 알 수 없는 오류: {e}")
            exit()

# 프로그램 시작 시 모델 로드
load_model()

# ---------------------------------------------------

def mask_text(text):
    """색상 코드(&c 등) 보호"""
    formatting_matches = re.findall(r'&[0-9a-zA-Z]', text)
    masked_text = text
    for i, match in enumerate(formatting_matches):
        masked_text = masked_text.replace(match, f'★{i}★', 1)
    return masked_text, formatting_matches

def unmask_text(text, matches):
    """색상 코드 복구"""
    for i, match in enumerate(matches):
        pattern = r'★\s*' + str(i) + r'\s*★'
        text = re.sub(pattern, match, text, count=1)
    
    # 후처리: &와 코드 사이 공백 제거, 잘못된 한글 붙음 수정
    text = re.sub(r'& \s([0-9a-zA-Z])', r'&\1', text)
    text = re.sub(r'&([가-힣])', r'\1', text)
    return text

def collect_values(data, collector_set):
    """번역할 텍스트 수집"""
    if isinstance(data, dict):
        for v in data.values():
            collect_values(v, collector_set)
    elif isinstance(data, list):
        for item in data:
            collect_values(item, collector_set)
    elif isinstance(data, str):
        # 너무 짧거나 시스템 코드는 제외
        if data.strip() and not data.startswith("{") and len(data) > 1:
            collector_set.add(data)

def apply_translations(data, translation_map):
    """번역 적용"""
    if isinstance(data, dict):
        return {k: apply_translations(v, translation_map) for k, v in data.items()}
    elif isinstance(data, list):
        return [apply_translations(item, translation_map) for item in data]
    elif isinstance(data, str):
        return translation_map.get(data, data)
    else:
        return data

def translate_batch(text_list, batch_size=32):
    """
    NLLB 모델을 이용한 배치 번역
    """
    translation_map = {}
    total = len(text_list)
    
    # [핵심] 한국어(Target Language) ID 가져오기 (kor_Hang)
    # lang_code_to_id 속성 대신 convert_tokens_to_ids 사용 (안전함)
    try:
        target_lang_id = tokenizer.convert_tokens_to_ids("kor_Hang")
    except:
        print("⚠️ 한국어 토큰 ID를 찾을 수 없어 자동 감지로 진행합니다.")
        target_lang_id = None

    for i in range(0, total, batch_size):
        batch = text_list[i : i + batch_size]

        print(f"  [AI 처리 중] {i}/{total} 문장 처리... ", end='\r')
        
        batch_masked = []
        batch_matches = []
        
        for text in batch:
            m_text, matches = mask_text(text)
            batch_masked.append(m_text)
            batch_matches.append(matches)
        
        try:
            # 1. 토큰화
            inputs = tokenizer(batch_masked, return_tensors="pt", padding=True, truncation=True)
            
            # 2. 번역 생성 (한국어로 강제 설정)
            generate_kwargs = {"max_length": 128}
            if target_lang_id is not None:
                generate_kwargs["forced_bos_token_id"] = target_lang_id

            translated_tokens = model.generate(**inputs, **generate_kwargs)
            
            # 3. 디코딩
            decoded_batch = tokenizer.batch_decode(translated_tokens, skip_special_tokens=True)
            
            # 4. 언마스킹 및 저장
            for j, translated_text in enumerate(decoded_batch):
                original_text = batch[j]
                matches = batch_matches[j]
                final_text = unmask_text(translated_text, matches)
                translation_map[original_text] = final_text
                
        except Exception as e:
            # 오류 발생 시 원본 유지
            for item in batch:
                translation_map[item] = item

    return translation_map

def translate_recursive(json_data):
    """메인 호출 함수"""
    collector = set()
    collect_values(json_data, collector)
    unique_texts = list(collector)
    
    if not unique_texts:
        return json_data

    # 배치 번역 실행
    translation_map = translate_batch(unique_texts)
    
    # 결과 적용
    return apply_translations(json_data, translation_map)