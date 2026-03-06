from __future__ import annotations

from dataclasses import dataclass
import re


SOURCE_TEXT = """
本日学んだこととして、健康的な身体を維持するためには緑黄色野菜や海藻類を積極的に摂取することが重要であると理解した。特にホウレンソウや人参、かぼちゃ、ピーマンなどの色の濃い野菜にはビタミンが多く含まれており、これらを日常の食生活に取り入れることが大切であると感じた。ビタミンは、タンパク質や炭水化物、脂質といった三大栄養素が体内で正常に働くために欠かせない栄養素であり、体が栄養を効率よく吸収するためにも重要な役割を果たしていると学んだ。キャベツなどの淡色野菜に含まれるビタミンなどの栄養量が緑黄色野菜の半分程度であるという話には衝撃を受けたが、今後は緑黄色野菜を意識して摂取していきたいと思った。

また、野菜スティックのような手軽な食品もあるが、実際には人参など限られた野菜しか摂取できない場合も多く、十分な栄養を摂るためには日頃からさまざまな種類の野菜を意識して食べる必要があると感じた。

さらに、人が太る仕組みについても学び、体重が増えると内臓も大きくなり、それに伴って小腸の柔毛の面積が広がることがあるという説明が印象に残った。柔毛の面積が広がると栄養の吸収効率が高くなり、必要以上に栄養を取り込みやすくなるため、少ない食事でも太りやすくなってしまう可能性があるという点は非常に興味深かった。

また、運動に関しても単に回数をこなすことより、鍛えたい部位にしっかりと負荷がかかっているかを意識しながら行うことが大切であると学んだ。これまでトレーナーの方に教えていただきながら器具を使う機会がほとんどなかったため、一つ一つの動作と対象部位の状態を意識して行う運動方法はとても学びになったと感じた。明日も本日伺った内容を積極的に実践していきたいと思う。
""".strip()


HEALTH_FILTER_KEYWORDS = (
    "健康",
    "野菜",
    "海藻",
    "ビタミン",
    "栄養",
    "太る",
    "体重",
    "小腸",
    "柔毛",
    "運動",
    "負荷",
)


@dataclass(frozen=True)
class Topic:
    name: str
    keywords: tuple[str, ...]
    summary: str


TOPICS: tuple[Topic, ...] = (
    Topic(
        name="野菜とビタミン",
        keywords=(
            "緑黄色野菜",
            "海藻",
            "ホウレンソウ",
            "人参",
            "かぼちゃ",
            "ピーマン",
            "ビタミン",
            "淡色野菜",
            "キャベツ",
            "重要",
        ),
        summary="緑黄色野菜や海藻類を意識して摂ること、特に色の濃い野菜からビタミンを確保することが重要です。",
    ),
    Topic(
        name="野菜の種類バランス",
        keywords=("野菜スティック", "限られた野菜", "さまざまな種類", "十分な栄養"),
        summary="手軽な食品だけに偏らず、日常的に多種類の野菜を食べて栄養の偏りを防ぐことが必要です。",
    ),
    Topic(
        name="太りやすさの仕組み",
        keywords=(
            "太る",
            "太りやすい",
            "太りやすく",
            "仕組み",
            "体重",
            "内臓",
            "小腸",
            "柔毛",
            "吸収効率",
            "少ない食事",
        ),
        summary="体重増加に伴って吸収面積が広がると、栄養吸収効率が上がり、少ない食事でも太りやすくなる可能性があります。",
    ),
    Topic(
        name="運動のやり方",
        keywords=("運動", "回数", "鍛えたい部位", "負荷", "動作", "器具", "トレーナー"),
        summary="運動は回数だけでなく、対象部位に適切な負荷がかかっているかを意識して行うことが大切です。",
    ),
)


class HealthChatbot:
    def __init__(self, source_text: str):
        self.source_text = source_text
        self.health_sentences = self._extract_health_sentences(source_text)
        self.topic_evidence = self._build_topic_evidence()

    @staticmethod
    def _split_sentences(text: str) -> list[str]:
        sentences = re.split(r"(?<=[。！？])\s*", text)
        return [s.strip() for s in sentences if s.strip()]

    def _extract_health_sentences(self, text: str) -> list[str]:
        sentences = self._split_sentences(text)
        return [s for s in sentences if any(k in s for k in HEALTH_FILTER_KEYWORDS)]

    def _build_topic_evidence(self) -> dict[str, list[str]]:
        evidence_map: dict[str, list[str]] = {}
        for topic in TOPICS:
            matched = [
                sentence
                for sentence in self.health_sentences
                if any(keyword in sentence for keyword in topic.keywords)
            ]
            evidence_map[topic.name] = matched[:3]
        return evidence_map

    def get_extracted_points(self) -> list[str]:
        points: list[str] = []
        for topic in TOPICS:
            points.append(f"{topic.name}: {topic.summary}")
        return points

    def answer(self, question: str) -> str:
        if not question.strip():
            return "質問を入力してください。"

        if any(word in question for word in ("要約", "まとめ", "一覧", "抜粋", "学んだこと")):
            lines = ["抽出した健康情報です。"]
            lines.extend(f"- {point}" for point in self.get_extracted_points())
            return "\n".join(lines)

        best_topic = None
        best_score = 0

        for topic in TOPICS:
            score = sum(self._keyword_score(question, keyword) for keyword in topic.keywords)
            if score > best_score:
                best_score = score
                best_topic = topic

        if best_topic is None:
            return (
                "質問に対応する情報を特定できませんでした。"
                "\n例:『緑黄色野菜の重要性は？』『太りやすくなる仕組みは？』『運動時のポイントは？』"
            )

        evidence = self.topic_evidence.get(best_topic.name, [])
        lines = [f"関連トピック: {best_topic.name}", f"回答: {best_topic.summary}"]

        if evidence:
            lines.append("根拠（抜粋）:")
            lines.extend(f"- {line}" for line in evidence)

        return "\n".join(lines)

    @staticmethod
    def _keyword_score(question: str, keyword: str) -> int:
        if keyword in question:
            return 2

        # 活用語の取りこぼしを減らすため、末尾1文字を除いた部分一致も許可する。
        if len(keyword) >= 3 and keyword[:-1] in question:
            return 1

        return 0


def run_cli() -> None:
    bot = HealthChatbot(SOURCE_TEXT)
    print("健康情報チャットボットを開始します。終了するには 'exit' と入力してください。")
    print("最初に抽出した健康情報を表示します。")
    for point in bot.get_extracted_points():
        print(f"- {point}")

    while True:
        question = input("\n質問> ").strip()
        if question.lower() in {"exit", "quit"}:
            print("終了します。")
            break
        print(bot.answer(question))


if __name__ == "__main__":
    run_cli()
