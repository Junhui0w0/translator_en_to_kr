import os
import zipfile
import json
import sys
import concurrent.futures
import time

# offline_translator.py 모듈 불러오기
try:
    from offline_translator import translate_recursive
except ImportError:
    print("오류: 'offline_translator.py' 파일을 찾을 수 없습니다.")
    sys.exit()

def get_mod_id_from_path(path_parts):
    try:
        if 'assets' in path_parts:
            idx = path_parts.index('assets')
            if idx + 1 < len(path_parts):
                return path_parts[idx + 1]
    except ValueError:
        pass
    return None

def process_translation_task(task_info):
    """스레드 작업 단위"""
    mod_id = task_info['mod_id']
    raw_data = task_info['data']
    source = task_info['source_name']
    
    try:
        # 번역 수행
        translated = translate_recursive(raw_data)
        return {
            'mod_id': mod_id,
            'translated_data': translated,
            'success': True,
            'source': source
        }
    except Exception as e:
        print(f"[실패] {source} 번역 중 오류: {e}")
        return {'success': False, 'source': source}

def create_translated_resource_pack_parallel(root_dir, output_zip_name="translator_EN_to_KR.zip"):
    # 중복 방지 및 병합을 위한 버퍼
    merged_buffer = {}
    tasks = []

    print(f"=== 1단계: 파일 탐색 및 데이터 수집 중... ({root_dir}) ===")
    
    # 1. 파일 탐색 (Main Thread)
    for root, dirs, files in os.walk(root_dir):
        for file in files:
            file_path = os.path.join(root, file)
            
            # CASE A: 일반 파일
            if file == "en_us.json":
                parts = file_path.replace('\\', '/').split('/')
                mod_id = get_mod_id_from_path(parts)
                if mod_id:
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        tasks.append({'mod_id': mod_id, 'data': data, 'source_name': file_path})
                    except: pass

            # CASE B: 압축 파일 (.jar, .zip)
            elif file.lower().endswith(('.jar', '.zip')):
                try:
                    with zipfile.ZipFile(file_path, 'r') as in_zip:
                        targets = [f for f in in_zip.namelist() if f.endswith("en_us.json")]
                        for target in targets:
                            parts = target.split('/')
                            mod_id = get_mod_id_from_path(parts)
                            if mod_id:
                                with in_zip.open(target) as f:
                                    data = json.load(f)
                                tasks.append({
                                    'mod_id': mod_id, 
                                    'data': data, 
                                    'source_name': f"{file}::{target}"
                                })
                except: pass

    total_tasks = len(tasks)
    print(f"=== 탐색 완료: 총 {total_tasks}개의 번역 대상 파일 발견 ===")
    
    if total_tasks == 0:
        print("번역할 파일이 없습니다. 종료합니다.")
        return

    # 2. 병렬 번역 수행
    # AI 모델은 메모리를 많이 쓰므로 스레드를 3개 정도로 제한 (안정성)
    max_workers = 2
    print(f"=== 2단계: AI 오프라인 병렬 번역 시작 (Worker: {max_workers}) ===")
    
    completed_count = 0
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_task = {executor.submit(process_translation_task, task): task for task in tasks}
        
        for future in concurrent.futures.as_completed(future_to_task):
            result = future.result()
            
            if result['success']:
                mod_id = result['mod_id']
                translated_data = result['translated_data']
                
                # 병합 로직
                save_path = f"assets/{mod_id}/lang/ko_kr.json"
                
                if save_path not in merged_buffer:
                    merged_buffer[save_path] = {}
                
                merged_buffer[save_path].update(translated_data)
                
                completed_count += 1
                # 진행률 표시
                print(f"\r[진행률] {completed_count}/{total_tasks} 완료 ({result['source']})", end="")

    print("\n=== 번역 및 병합 완료! ===")

    # 3. ZIP 생성
    print(f"=== 3단계: 리소스팩 생성 중 ({output_zip_name}) ===")
    
    pack_mcmeta = {
        "pack": {
            "pack_format": 15,
            "description": "Auto Translated Resource Pack (EN -> KR)"
        }
    }

    with zipfile.ZipFile(output_zip_name, 'w', zipfile.ZIP_DEFLATED) as out_zip:
        out_zip.writestr("pack.mcmeta", json.dumps(pack_mcmeta, indent=4))
        
        for path, data in merged_buffer.items():
            json_str = json.dumps(data, indent=4, ensure_ascii=False)
            out_zip.writestr(path, json_str)

    print(f"=== 모든 작업 끝! 파일 위치: {os.path.abspath(output_zip_name)} ===")

if __name__ == "__main__":
    # ▼▼▼ 경로를 본인의 모드팩 폴더로 수정하세요 ▼▼▼
    target_directory = r"C:\Users\Sentinel\Desktop\dev31\자동화스크립트\test" 
    
    start_time = time.time()
    create_translated_resource_pack_parallel(target_directory)
    print(f"총 소요 시간: {time.time() - start_time:.2f}초")