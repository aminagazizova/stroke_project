from collections import Counter


AMOUNT_THRESHOLD = 100000


BLACKLISTED_COUNTERPARTIES = {
    "ООО ИТИС",
    "ИП КФУ"
}


def detect_large_transactions(operations):

    findings = []

    for op in operations:

        if op["amount"] > AMOUNT_THRESHOLD:

            findings.append({
                "ruleCode": "R1",
                "ruleName": "Крупная операция",
                "riskLevel": "MEDIUM",
                "description": f"Операция на сумму {op['amount']} превышает порог"
            })

    return findings


def detect_missing_purchase_book_matches(
        bank_operations,
        purchase_book_operations
):

    findings = []

    purchase_ids = {
        op["operationId"]
        for op in purchase_book_operations
    }

    for op in bank_operations:

        if op["operationId"] not in purchase_ids:

            findings.append({
                "ruleCode": "R2",
                "ruleName": "Нет записи в книге покупок",
                "riskLevel": "HIGH",
                "description": "Операция отсутствует в книге покупок"
            })

    return findings


def detect_missing_sales_book_matches(
        bank_operations,
        sales_book_operations
):

    findings = []

    sales_ids = {
        op["operationId"]
        for op in sales_book_operations
    }

    for op in bank_operations:

        if op["operationId"] not in sales_ids:

            findings.append({
                "ruleCode": "R3",
                "ruleName": "Нет записи в книге продаж",
                "riskLevel": "HIGH",
                "description": "Операция отсутствует в книге продаж"
            })

    return findings


def detect_duplicates(operations):

    findings = []

    seen = Counter(
        (
            op["date"],
            op["amount"],
            op["counterparty"]
        )
        for op in operations
    )

    for key, count in seen.items():

        if count > 1:

            findings.append({
                "ruleCode": "R4",
                "ruleName": "Дублирующая операция",
                "riskLevel": "MEDIUM",
                "description": "Обнаружены дублирующиеся операции"
            })

    return findings


def detect_blacklisted_counterparties(operations):

    findings = []

    for op in operations:

        if op["counterparty"] in BLACKLISTED_COUNTERPARTIES:

            findings.append({
                "ruleCode": "R5",
                "ruleName": "Подозрительный контрагент",
                "riskLevel": "HIGH",
                "description": f"Контрагент {op['counterparty']} находится в blacklist"
            })

    return findings


def calculate_risk_score(
        bank_operations,
        purchase_book_operations,
        sales_book_operations
):

    findings = []

    findings += detect_large_transactions(bank_operations)

    findings += detect_missing_purchase_book_matches(
        bank_operations,
        purchase_book_operations
    )

    findings += detect_missing_sales_book_matches(
        bank_operations,
        sales_book_operations
    )

    findings += detect_duplicates(bank_operations)

    findings += detect_blacklisted_counterparties(
        bank_operations
    )

    score = len(findings) * 10

    if score <= 20:
        level = "LOW"
    elif score <= 50:
        level = "MEDIUM"
    else:
        level = "HIGH"

    return score, level, findings