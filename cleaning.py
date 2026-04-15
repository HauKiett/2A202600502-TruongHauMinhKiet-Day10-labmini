import json
from typing import Any, Dict, List, Optional


def _is_valid_email(value: Any) -> bool:
    return isinstance(value, str) and '@' in value and len(value.split('@', 1)[0]) > 0


def obfuscate_email(value: Any) -> Any:
    if not _is_valid_email(value):
        return value

    username, domain = value.split('@', 1)
    return f"{username[0]}***@{domain}"


def _parse_price(raw_price: Any) -> Optional[float]:
    if isinstance(raw_price, (int, float)):
        return float(raw_price)

    if isinstance(raw_price, str):
        try:
            return float(raw_price)
        except ValueError:
            return None

    return None


def _load_json(path: str) -> List[Dict[str, Any]]:
    with open(path, 'r', encoding='utf-8') as file_obj:
        return json.load(file_obj)


def _save_json(path: str, payload: List[Dict[str, Any]]) -> None:
    with open(path, 'w', encoding='utf-8') as file_obj:
        json.dump(payload, file_obj, indent=4, ensure_ascii=False)


def _should_exclude(record: Dict[str, Any], seen_ids: set) -> bool:
    record_id = record.get('id')
    if record_id is None or record_id in seen_ids:
        return True

    price = _parse_price(record.get('price'))
    if price is None:
        return False

    return price < 0 or price > 5000


def _sanitize_record(record: Dict[str, Any]) -> Dict[str, Any]:
    clean_record = dict(record)
    clean_record.pop('name', None)

    if 'email' in clean_record:
        clean_record['email'] = obfuscate_email(clean_record['email'])

    return clean_record


def clean_data(input_file: str, output_file: str) -> None:
    try:
        raw_data = _load_json(input_file)
    except FileNotFoundError:
        print(f"Error: {input_file} not found.")
        return
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {input_file}.")
        return

    cleaned_records: List[Dict[str, Any]] = []
    seen_ids: set = set()

    for record in raw_data:
        if not isinstance(record, dict):
            continue

        if _should_exclude(record, seen_ids):
            continue

        seen_ids.add(record.get('id'))
        cleaned_records.append(_sanitize_record(record))

    _save_json(output_file, cleaned_records)
    print(f"Successfully sanitized data. Output saved to {output_file}")
    print(f"Original records: {len(raw_data)}")
    print(f"Sanitized records: {len(cleaned_records)}")


if __name__ == '__main__':
    INPUT_PATH = 'toxic_sample.json'
    OUTPUT_PATH = 'sanitized_sample.json'
    clean_data(INPUT_PATH, OUTPUT_PATH)
