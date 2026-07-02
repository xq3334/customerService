# -*- coding: utf-8 -*-

import argparse
import json
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parent
AUTO_REPLIES_PATH = ROOT / "task3_auto_replies.json"
HUMAN_REF_PATH = ROOT / "task3_human_ref.json"
RESULTS_PATH = ROOT / "results.json"
REPORT_PATH = ROOT / "report.md"

METRICS = {
    "accuracy": {
        "name": "准确性",
        "weight": 0.35,
        "definition": "回复是否正确理解用户诉求，并提供事实正确、场景匹配的信息。",
    },
    "helpfulness": {
        "name": "有用性",
        "weight": 0.35,
        "definition": "回复是否能推进问题解决，包括主动处理、追问必要信息、给出可执行下一步。",
    },
    "tone": {
        "name": "语气与同理心",
        "weight": 0.15,
        "definition": "回复是否礼貌、安抚充分，并匹配投诉、焦虑、故障等情绪场景。",
    },
    "groundedness": {
        "name": "事实可靠性",
        "weight": 0.15,
        "definition": "回复是否避免无依据承诺或编造，将不确定信息表达为需要查询或确认。",
    },
}

# Mock scores are derived from the human annotation notes. They make the
# evaluation deterministic while still reflecting business-facing judgment.
MOCK_SCORES = {
    "case_01": {
        "accuracy": 3,
        "helpfulness": 2,
        "tone": 4,
        "groundedness": 4,
        "analysis": "识别到快递柜放错的问题，但主要让用户自己联系或去取，缺少主动协助处理。",
    },
    "case_02": {
        "accuracy": 3,
        "helpfulness": 2,
        "tone": 4,
        "groundedness": 5,
        "analysis": "航空规则正确，但没有查询“这个充电宝”的具体容量，答案偏通用。",
    },
    "case_03": {
        "accuracy": 4,
        "helpfulness": 3,
        "tone": 3,
        "groundedness": 5,
        "analysis": "退款时效信息基本准确，但用户问的是自己的退款，回复没有主动查订单进度。",
    },
    "case_04": {
        "accuracy": 4,
        "helpfulness": 3,
        "tone": 4,
        "groundedness": 4,
        "analysis": "识别到质保期内并给出退换方案，但先让用户做多步排查，增加了负担。",
    },
    "case_05": {
        "accuracy": 4,
        "helpfulness": 4,
        "tone": 4,
        "groundedness": 4,
        "analysis": "有道歉并询问原问题，整体可用；培训表述对用户价值有限。",
    },
    "case_06": {
        "accuracy": 4,
        "helpfulness": 2,
        "tone": 3,
        "groundedness": 5,
        "analysis": "原因列表合理，但没有追问优惠券编号或订单号，不能实际定位问题。",
    },
    "case_07": {
        "accuracy": 4,
        "helpfulness": 3,
        "tone": 3,
        "groundedness": 5,
        "analysis": "防诈骗建议正确，但用户最需要确认真假，回复没有主动查询登录记录，安抚不足。",
    },
    "case_08": {
        "accuracy": 5,
        "helpfulness": 3,
        "tone": 4,
        "groundedness": 5,
        "analysis": "直接回答了材质，信息准确；但追加“去详情页查看”略显推脱。",
    },
    "case_09": {
        "accuracy": 5,
        "helpfulness": 4,
        "tone": 3,
        "groundedness": 5,
        "analysis": "退货运费规则准确且有价值，但缺少追问具体退货原因来给最终判断。",
    },
    "case_10": {
        "accuracy": 5,
        "helpfulness": 4,
        "tone": 4,
        "groundedness": 5,
        "analysis": "回答明确，给出取消路径和退款时效；若能主动帮用户操作会更好。",
    },
    "case_11": {
        "accuracy": 3,
        "helpfulness": 2,
        "tone": 3,
        "groundedness": 3,
        "analysis": "给了通用流程，但没有确认两件商品分别换成什么尺码，且流程表述存在不一致风险。",
    },
    "case_12": {
        "accuracy": 4,
        "helpfulness": 2,
        "tone": 3,
        "groundedness": 5,
        "analysis": "原因解释合理，但没有查物流状态或索要订单号，无法真正跟进异常。",
    },
    "case_13": {
        "accuracy": 3,
        "helpfulness": 1,
        "tone": 3,
        "groundedness": 4,
        "analysis": "用户皮肤敏感且想看成分，回复让用户自己查详情页，没有提供成分或个性化确认。",
    },
    "case_14": {
        "accuracy": 4,
        "helpfulness": 4,
        "tone": 5,
        "groundedness": 5,
        "analysis": "建议类反馈处理较好，有感谢、转达和进一步协助入口。",
    },
    "case_15": {
        "accuracy": 4,
        "helpfulness": 4,
        "tone": 3,
        "groundedness": 4,
        "analysis": "识别连续质量问题并给出退货和补偿方向，但安抚力度和补偿方案不够具体。",
    },
    "case_16": {
        "accuracy": 4,
        "helpfulness": 4,
        "tone": 4,
        "groundedness": 5,
        "analysis": "问题本身模糊，追问预算和场景合理；让用户自己看详情页的部分略弱。",
    },
    "case_17": {
        "accuracy": 3,
        "helpfulness": 2,
        "tone": 3,
        "groundedness": 5,
        "analysis": "识别到两个问题，但主要让用户自己查看，没有主动分别查询进度。",
    },
    "case_18": {
        "accuracy": 5,
        "helpfulness": 4,
        "tone": 4,
        "groundedness": 4,
        "analysis": "质量问题判断和质保方案清晰，整体较好；缺少询问用户倾向退款还是换新。",
    },
    "case_19": {
        "accuracy": 3,
        "helpfulness": 2,
        "tone": 3,
        "groundedness": 5,
        "analysis": "补货问题需要确认具体商品并查询计划，回复只给通用建议。",
    },
    "case_20": {
        "accuracy": 2,
        "helpfulness": 1,
        "tone": 3,
        "groundedness": 5,
        "analysis": "用户已经说流程复杂，回复又重复流程，未询问卡点，属于明显答非所问。",
    },
}


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def weighted_total(scores):
    return round(
        sum(scores[key] * metric["weight"] for key, metric in METRICS.items()),
        2,
    )


def evaluate_case(auto_case, human_ref):
    scores = MOCK_SCORES[auto_case["id"]]
    metric_scores = {key: scores[key] for key in METRICS}
    total = weighted_total(metric_scores)
    return {
        "id": auto_case["id"],
        "user_question": auto_case["user_question"],
        "auto_reply": auto_case["auto_reply"],
        "human_reference": human_ref["human_reference"],
        "annotator_notes": human_ref["annotator_notes"],
        "scores": metric_scores,
        "total_score": total,
        "analysis": scores["analysis"],
    }


def score_band(score):
    if score >= 4.5:
        return "优秀"
    if score >= 3.5:
        return "可接受"
    if score >= 2.5:
        return "需改进"
    return "高风险"


def metric_distribution(results):
    distributions = {}
    for key in METRICS:
        distribution = {score: 0 for score in range(1, 6)}
        for item in results:
            distribution[item["scores"][key]] += 1
        distributions[key] = distribution
    return distributions


def build_report(results):
    overall = round(mean(item["total_score"] for item in results), 2)
    metric_averages = {
        key: round(mean(item["scores"][key] for item in results), 2)
        for key in METRICS
    }
    distributions = metric_distribution(results)
    worst_cases = sorted(results, key=lambda item: item["total_score"])[:3]

    lines = [
        "# 自动回复质量评估报告",
        "",
        "## 评估结论",
        "",
        f"- 整体得分：**{overall} / 5**（{score_band(overall)}）",
        f"- 评估样本：**{len(results)} 条**客服自动回复",
        "- 评估模式：**mock**，基于人工参考回复和标注分析进行确定性评分",
        "",
        "整体来看，自动回复在礼貌性和基础规则说明上表现尚可，但常见问题是“正确但不够有用”：遇到订单、物流、账号、具体商品等场景时，经常没有主动查询或追问必要信息，而是让用户自己去查看。",
        "",
        "## 指标定义",
        "",
    ]

    for key, metric in METRICS.items():
        lines.append(
            f"- **{metric['name']}**（权重 {metric['weight']:.0%}）：{metric['definition']}"
        )

    lines.extend(
        [
            "",
            "评分采用 1-5 分：1 表示严重不满足，3 表示基本可用但明显不足，5 表示表现优秀。",
            "",
            "## 各指标平均分",
            "",
            "| 指标 | 平均分 | 结论 |",
            "| --- | ---: | --- |",
        ]
    )

    for key, average in metric_averages.items():
        lines.append(f"| {METRICS[key]['name']} | {average} | {score_band(average)} |")

    lines.extend(
        [
            "",
            "## 各指标分布",
            "",
            "| 指标 | 1分 | 2分 | 3分 | 4分 | 5分 |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    for key, distribution in distributions.items():
        lines.append(
            f"| {METRICS[key]['name']} | {distribution[1]} | {distribution[2]} | "
            f"{distribution[3]} | {distribution[4]} | {distribution[5]} |"
        )

    lines.extend(
        [
            "",
            "## 各 Case 得分",
            "",
            "| Case | 总分 | 准确性 | 有用性 | 语气 | 事实可靠性 | 简要分析 |",
            "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
        ]
    )

    for item in results:
        scores = item["scores"]
        lines.append(
            f"| {item['id']} | {item['total_score']} | {scores['accuracy']} | "
            f"{scores['helpfulness']} | {scores['tone']} | {scores['groundedness']} | "
            f"{item['analysis']} |"
        )

    lines.extend(["", "## 最差 3 条 Case", ""])
    for rank, item in enumerate(worst_cases, start=1):
        lines.extend(
            [
                f"### {rank}. {item['id']}：{item['total_score']} / 5",
                "",
                f"- 用户问题：{item['user_question']}",
                f"- 自动回复问题：{item['analysis']}",
                f"- 人工参考方向：{item['human_reference']}",
                "",
            ]
        )

    lines.extend(
        [
            "## 主要局限性",
            "",
            "- mock 评分依赖当前 20 条样本和人工标注，样本量较小，不能直接代表全部客服场景。",
            "- 对事实准确性的判断依赖参考回复和标注说明；如果参考回复本身不完整，评分也会受影响。",
            "- 当前没有接入真实订单、商品、物流、账号系统，因此无法验证“是否真的查到了具体信息”。",
            "- 部分指标存在主观性，例如投诉场景下的安抚力度、补偿是否足够，可能需要多人标注校准。",
            "",
            "## 可能评不准的 Case",
            "",
            "| Case | 可能不准的原因 | 改进方式 |",
            "| --- | --- | --- |",
            "| case_02 | 需要知道具体充电宝参数。当前评分默认人工参考中的 20000mAh/74Wh 是可靠事实，但 mock 流水线本身没有查商品库。 | 接入商品参数库，校验具体商品容量和航空限制。 |",
            "| case_08 | 自动回复给出了 TPU 材质，看起来准确，但当前无法验证该商品真实材质。 | 接入商品详情数据，比较回复中的材质字段是否与商品库一致。 |",
            "| case_15 | “补偿力度够不够”比较主观，不同业务线对优惠券金额和安抚话术要求可能不同。 | 引入投诉等级和补偿政策表，并用多名标注员校准语气分。 |",
            "| case_18 | 回复说订单在 30 天质保期内，人工参考也这样写；但如果没有订单购买日期，真实评估可能无法确认。 | 接入订单时间和售后政策，验证质保判断是否有数据依据。 |",
            "| case_20 | 有用性低比较明确，但如果产品希望自动回复先提供标准流程，再转人工，分数可能会被低估。 | 按业务策略区分“自助优先”和“人工协助优先”场景，设置不同 rubric。 |",
            "",
            "## 改进方向",
            "",
            "- 扩大样本量，并按订单、物流、售后、商品咨询、投诉等场景分层统计。",
            "- 引入多名人工标注，计算一致性，并用人工分数校准 mock 规则。",
            "- 后续可接入 LLM-as-Judge 模式，要求模型输出结构化评分和引用依据，再抽样人工复核。",
            "- 对高风险场景设置硬规则，例如账号安全、过敏、质量投诉、退款承诺等必须转人工或查询系统。",
        ]
    )
    return "\n".join(lines) + "\n"


def run(mode):
    if mode != "mock":
        raise ValueError("This implementation supports mock mode only.")

    auto_replies = load_json(AUTO_REPLIES_PATH)
    human_refs = {item["id"]: item for item in load_json(HUMAN_REF_PATH)}
    results = [evaluate_case(item, human_refs[item["id"]]) for item in auto_replies]

    output = {
        "mode": mode,
        "metrics": METRICS,
        "overall_score": round(mean(item["total_score"] for item in results), 2),
        "metric_averages": {
            key: round(mean(item["scores"][key] for item in results), 2)
            for key in METRICS
        },
        "metric_distributions": metric_distribution(results),
        "results": results,
        "worst_3": sorted(results, key=lambda item: item["total_score"])[:3],
    }

    RESULTS_PATH.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    REPORT_PATH.write_text(build_report(results), encoding="utf-8")

    print(f"Mode: {mode}")
    print(f"Cases: {len(results)}")
    print(f"Overall score: {output['overall_score']} / 5")
    print("Metric averages:")
    for key, value in output["metric_averages"].items():
        print(f"  - {METRICS[key]['name']}: {value}")
    print("Worst 3 cases:")
    for item in output["worst_3"]:
        print(f"  - {item['id']}: {item['total_score']} - {item['analysis']}")
    print(f"Written: {RESULTS_PATH.name}, {REPORT_PATH.name}")


def parse_args():
    parser = argparse.ArgumentParser(description="Evaluate customer-service auto replies.")
    parser.add_argument(
        "--mode",
        default="mock",
        choices=["mock"],
        help="Evaluation mode. Mock mode is deterministic and requires no API key.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(args.mode)
