#!/usr/bin/env python3
"""
宝くじシミュレーター

本シミュレーターは、宝くじ購入と当選を再現する。
- 200組 × 各組10万枚（番号: 100000〜199999）
- 1セット10枚、3000円
- 購入方法: 連番、バラ
- 購入上限: 合計33セット
"""

import random
from typing import NamedTuple


# ===== 定数定義 =====
TOTAL_GROUPS = 200  # 組の総数
MIN_NUMBER = 100000  # 番号の最小値
MAX_NUMBER = 199999  # 番号の最大値
NUMBERS_PER_GROUP = 100000  # 1組あたりの枚数

SET_SIZE = 10  # 1セットの枚数
SET_PRICE = 3000  # 1セットの価格（円）
MAX_TOTAL_SETS = 33  # 購入上限セット数

# 当選確率（分母）
PROB_1ST = 10_000_000
PROB_FRONT_BACK = 10_000_000 // 2  # 前後それぞれ
PROB_2ND = 1_000_000
PROB_3RD = 100_000
PROB_4TH = 10_000
PROB_5TH = 1_000
PROB_6TH = 100
PROB_7TH = 10
PROB_GROUP_DIFF = 100_000

# 賞金（円）
PRIZE_1ST = 700_000_000
PRIZE_FRONT_BACK = 150_000_000
PRIZE_2ND = 10_000_000
PRIZE_3RD = 1_000_000
PRIZE_4TH = 100_000
PRIZE_5TH = 10_000
PRIZE_6TH = 3_000
PRIZE_7TH = 300
PRIZE_GROUP_DIFF = 100_000


class Ticket(NamedTuple):
    """宝くじ1枚を表すクラス"""
    group: int  # 組番号（1〜200）
    number: int  # 番号（100000〜199999）


class WinningNumbers:
    """当選番号を管理するクラス"""

    def __init__(self):
        # 1等の当選番号を生成
        self.first_prize_group = random.randint(1, TOTAL_GROUPS)
        self.first_prize_number = random.randint(MIN_NUMBER, MAX_NUMBER)

        # 前後賞の番号
        self.front_number = self.first_prize_number - 1 if self.first_prize_number > MIN_NUMBER else None
        self.back_number = self.first_prize_number + 1 if self.first_prize_number < MAX_NUMBER else None

    def is_first_prize(self, ticket: Ticket) -> bool:
        """1等かどうかを判定"""
        return (ticket.group == self.first_prize_group and
                ticket.number == self.first_prize_number)

    def is_front_back_prize(self, ticket: Ticket) -> bool:
        """前後賞かどうかを判定"""
        if ticket.group != self.first_prize_group:
            return False
        return (ticket.number == self.front_number or
                ticket.number == self.back_number)

    def is_group_different_prize(self, ticket: Ticket) -> bool:
        """組違い賞かどうかを判定"""
        return (ticket.group != self.first_prize_group and
                ticket.number == self.first_prize_number)


def generate_renban_set() -> list[Ticket]:
    """連番1セットを生成"""
    group = random.randint(1, TOTAL_GROUPS)
    # 連続10枚なので、開始番号は100000〜199990
    start_number = random.randint(MIN_NUMBER, MAX_NUMBER - SET_SIZE + 1)
    # 下1桁が0から始まるようにする
    start_number = (start_number // 10) * 10

    return [Ticket(group, start_number + i) for i in range(SET_SIZE)]


def generate_bara_set() -> list[Ticket]:
    """バラ1セットを生成"""
    tickets = []
    # 10枚すべて異なる組番号から選ぶ
    groups = random.sample(range(1, TOTAL_GROUPS + 1), SET_SIZE)

    for i, group in enumerate(groups):
        # 下1桁が0〜9すべて異なるように
        last_digit = i
        # 下1桁以外の部分をランダムに決定
        base_number = random.randint(MIN_NUMBER // 10, (MAX_NUMBER - 9) // 10) * 10
        number = base_number + last_digit
        tickets.append(Ticket(group, number))

    return tickets


def check_win_by_probability(probability_denominator: int) -> bool:
    """確率に基づいて当選判定"""
    return random.randint(1, probability_denominator) == 1


def determine_prize(ticket: Ticket, winning_numbers: WinningNumbers) -> tuple[str, int]:
    """
    くじの当選判定を行う

    判定順: 1等 → 1等前後賞 → 2等 → 3等 → 4等 → 5等 → 6等 → 7等 → 組違い賞 → はずれ

    Returns:
        (等級名, 賞金) のタプル。はずれの場合は ("はずれ", 0)
    """
    # 1等判定
    if winning_numbers.is_first_prize(ticket):
        return ("1等", PRIZE_1ST)

    # 1等前後賞判定
    if winning_numbers.is_front_back_prize(ticket):
        return ("1等前後賞", PRIZE_FRONT_BACK)

    # 2等判定（確率ベース）
    if check_win_by_probability(PROB_2ND):
        return ("2等", PRIZE_2ND)

    # 3等判定
    if check_win_by_probability(PROB_3RD):
        return ("3等", PRIZE_3RD)

    # 4等判定
    if check_win_by_probability(PROB_4TH):
        return ("4等", PRIZE_4TH)

    # 5等判定
    if check_win_by_probability(PROB_5TH):
        return ("5等", PRIZE_5TH)

    # 6等判定
    if check_win_by_probability(PROB_6TH):
        return ("6等", PRIZE_6TH)

    # 7等判定
    if check_win_by_probability(PROB_7TH):
        return ("7等", PRIZE_7TH)

    # 組違い賞判定
    if winning_numbers.is_group_different_prize(ticket):
        return ("組違い賞", PRIZE_GROUP_DIFF)

    return ("はずれ", 0)


def simulate(renban_sets: int, bara_sets: int) -> dict:
    """
    シミュレーションを実行

    Args:
        renban_sets: 連番の購入セット数
        bara_sets: バラの購入セット数

    Returns:
        シミュレーション結果の辞書
    """
    # 入力検証
    total_sets = renban_sets + bara_sets
    if total_sets > MAX_TOTAL_SETS:
        raise ValueError(f"購入セット数の合計は{MAX_TOTAL_SETS}セットまでです（現在: {total_sets}セット）")
    if renban_sets < 0 or bara_sets < 0:
        raise ValueError("購入セット数は0以上である必要があります")

    # 当選番号を生成
    winning_numbers = WinningNumbers()

    # 連番を購入
    renban_tickets = []
    for _ in range(renban_sets):
        renban_tickets.extend(generate_renban_set())

    # バラを購入
    bara_tickets = []
    for _ in range(bara_sets):
        bara_tickets.extend(generate_bara_set())

    # 当選判定
    renban_results = {"total": 0, "wins": {}}
    bara_results = {"total": 0, "wins": {}}

    for ticket in renban_tickets:
        prize_name, prize_amount = determine_prize(ticket, winning_numbers)
        if prize_amount > 0:
            renban_results["total"] += prize_amount
            if prize_name not in renban_results["wins"]:
                renban_results["wins"][prize_name] = {"count": 0, "amount": 0}
            renban_results["wins"][prize_name]["count"] += 1
            renban_results["wins"][prize_name]["amount"] += prize_amount

    for ticket in bara_tickets:
        prize_name, prize_amount = determine_prize(ticket, winning_numbers)
        if prize_amount > 0:
            bara_results["total"] += prize_amount
            if prize_name not in bara_results["wins"]:
                bara_results["wins"][prize_name] = {"count": 0, "amount": 0}
            bara_results["wins"][prize_name]["count"] += 1
            bara_results["wins"][prize_name]["amount"] += prize_amount

    # 購入金額
    renban_cost = renban_sets * SET_SIZE * (SET_PRICE // SET_SIZE)
    bara_cost = bara_sets * SET_SIZE * (SET_PRICE // SET_SIZE)

    return {
        "renban_sets": renban_sets,
        "bara_sets": bara_sets,
        "renban_cost": renban_sets * SET_PRICE,
        "bara_cost": bara_sets * SET_PRICE,
        "renban_results": renban_results,
        "bara_results": bara_results,
        "total_prize": renban_results["total"] + bara_results["total"],
        "total_cost": (renban_sets + bara_sets) * SET_PRICE,
        "winning_numbers": {
            "group": winning_numbers.first_prize_group,
            "number": winning_numbers.first_prize_number
        }
    }


def format_amount(amount: int) -> str:
    """金額をフォーマット（3桁区切り）"""
    return f"{amount:,}"


def print_results(results: dict) -> None:
    """結果を出力"""
    print("=" * 60)
    print("宝くじシミュレーション結果")
    print("=" * 60)
    print()

    # 購入情報
    print(f"【購入情報】")
    print(f"  連番: {results['renban_sets']}セット（{results['renban_sets'] * SET_SIZE}枚）")
    print(f"  バラ: {results['bara_sets']}セット（{results['bara_sets'] * SET_SIZE}枚）")
    print(f"  購入金額: {format_amount(results['total_cost'])}円")
    print()

    # 1等当選番号
    wn = results["winning_numbers"]
    print(f"【1等当選番号】")
    print(f"  {wn['group']}組 {wn['number']}")
    print()

    # 等級の表示順序
    prize_order = ["1等", "1等前後賞", "2等", "3等", "4等", "5等", "6等", "7等", "組違い賞"]

    # 連番の結果
    print(f"【連番の当選結果】")
    renban = results["renban_results"]
    if renban["wins"]:
        for prize in prize_order:
            if prize in renban["wins"]:
                info = renban["wins"][prize]
                print(f"  {prize}: {info['count']}本 （{format_amount(info['amount'])}円）")
    else:
        print("  当選なし")
    print(f"  当選金額合計: {format_amount(renban['total'])}円")
    print()

    # バラの結果
    print(f"【バラの当選結果】")
    bara = results["bara_results"]
    if bara["wins"]:
        for prize in prize_order:
            if prize in bara["wins"]:
                info = bara["wins"][prize]
                print(f"  {prize}: {info['count']}本 （{format_amount(info['amount'])}円）")
    else:
        print("  当選なし")
    print(f"  当選金額合計: {format_amount(bara['total'])}円")
    print()

    # 総合結果
    print(f"【総合結果】")
    print(f"  全体の当選金額合計: {format_amount(results['total_prize'])}円")
    print(f"  購入金額: {format_amount(results['total_cost'])}円")
    profit = results['total_prize'] - results['total_cost']
    profit_str = f"+{format_amount(profit)}" if profit >= 0 else format_amount(profit)
    print(f"  収支: {profit_str}円")
    print("=" * 60)


def get_input() -> tuple[int, int]:
    """ユーザー入力を取得"""
    print("=" * 60)
    print("宝くじシミュレーター")
    print("=" * 60)
    print(f"・1セット = 10枚 = {format_amount(SET_PRICE)}円")
    print(f"・購入上限: 連番＋バラ合計{MAX_TOTAL_SETS}セットまで")
    print()

    while True:
        try:
            renban = int(input("連番の購入セット数を入力してください（0〜33）: "))
            if renban < 0:
                print("0以上の数値を入力してください。")
                continue
            if renban > MAX_TOTAL_SETS:
                print(f"{MAX_TOTAL_SETS}セット以下を入力してください。")
                continue
            break
        except ValueError:
            print("整数を入力してください。")

    remaining = MAX_TOTAL_SETS - renban
    while True:
        try:
            bara = int(input(f"バラの購入セット数を入力してください（0〜{remaining}）: "))
            if bara < 0:
                print("0以上の数値を入力してください。")
                continue
            if renban + bara > MAX_TOTAL_SETS:
                print(f"合計{MAX_TOTAL_SETS}セットまでです。あと{remaining}セット購入できます。")
                continue
            break
        except ValueError:
            print("整数を入力してください。")

    return renban, bara


def main():
    """メイン関数"""
    renban_sets, bara_sets = get_input()

    if renban_sets == 0 and bara_sets == 0:
        print("\n購入セット数が0のため、シミュレーションを終了します。")
        return

    print("\nシミュレーション実行中...\n")
    results = simulate(renban_sets, bara_sets)
    print_results(results)


if __name__ == "__main__":
    main()
