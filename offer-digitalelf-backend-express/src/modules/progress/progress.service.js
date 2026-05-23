import { progressRepository } from "./progress.repository.js";

const DIMS = [
  { key: "score_tech_avg", label: "技术能力" },
  { key: "score_logic_avg", label: "逻辑思维" },
  { key: "score_coverage_avg", label: "知识覆盖" },
  { key: "score_fluency_avg", label: "语言表达" },
  { key: "score_confidence_avg", label: "自信程度" },
];

const SUGGESTIONS = {
  score_tech_avg: {
    up: "技术能力持续提升中（+{change}分），项目实战练习效果显著。建议继续深入框架原理和性能优化方向。",
    down: "技术能力有所下滑，建议回归基础，针对薄弱知识点进行系统性复习和刻意练习。",
    stable: "技术能力保持平稳，建议突破舒适区，挑战更高难度的项目和技术栈。",
  },
  score_logic_avg: {
    up: "逻辑思维能力逐步增强（+{change}分），分析问题和解决问题的条理性在提升。",
    down: "逻辑思维得分下降，建议多做算法题和系统设计练习，培养结构化思维能力。",
    stable: "逻辑思维能力稳定，可尝试参与技术方案讨论和架构评审以进一步锻炼。",
  },
  score_coverage_avg: {
    up: "知识覆盖广度在扩展（+{change}分），建议保持多阅读技术文章和开源项目的习惯。",
    down: "知识覆盖有所收窄，建议关注前端新技术动态，每周至少阅读 2-3 篇技术博客。",
    stable: "知识覆盖保持稳定，建议跳出前端领域了解后端、DevOps 等关联技术以拓宽视野。",
  },
  score_fluency_avg: {
    up: "语言表达能力在提升（+{change}分），技术观点的表述越来越清晰有条理。",
    down: "语言表达有所退步，建议多进行模拟面试或技术分享以保持表达的流畅度。",
    stable: "语言表达稳定，建议通过技术演讲或写博客进一步提升表达的深度和感染力。",
  },
  score_confidence_avg: {
    up: "自信程度明显增强（+{change}分），面试状态越来越好，这种心态值得保持。",
    down: "自信程度有所下降，建议多回顾自己的进步和成功经验，面试前做好充分准备以增强信心。",
    stable: "自信程度稳定，建议在面试中尝试更主动地引导话题，展现更多技术热情。",
  },
};

const OVERALL_SUGGESTIONS = {
  up: "整体趋势向好，综合评分从 {first} 分提升至 {last} 分，进步 {change} 分。",
  down: "综合评分有所回落，从 {first} 分降至 {last} 分，需要引起重视。",
  stable: "综合评分保持平稳，整体水平在 {avg} 分左右，需要寻找突破口进一步提升。",
};

function calcTrend(values) {
  if (values.length < 2) {
    return { values, direction: "stable", change: 0 };
  }

  const first = values[0];
  const last = values[values.length - 1];
  const change = Math.round((last - first) * 10) / 10;

  let direction;
  if (change > 2) direction = "up";
  else if (change < -2) direction = "down";
  else direction = "stable";

  return { values, direction, change };
}

function avg(values) {
  return Math.round((values.reduce((a, b) => a + b, 0) / values.length) * 10) / 10;
}

function generateSuggestion(dimKey, trend) {
  const template = SUGGESTIONS[dimKey]?.[trend.direction] ?? "";
  return template.replace("{change}", String(Math.abs(trend.change)));
}

function generateOverallSummary(overallTrend, dimsTrend, weakest) {
  const lines = [];

  // 整体趋势
  if (overallTrend.values.length >= 2) {
    const tpl = OVERALL_SUGGESTIONS[overallTrend.direction];
    lines.push(
      tpl
        .replace("{first}", String(overallTrend.values[0]))
        .replace("{last}", String(overallTrend.values[overallTrend.values.length - 1]))
        .replace("{change}", String(Math.abs(overallTrend.change)))
        .replace("{avg}", String(avg(overallTrend.values)))
    );
  } else {
    lines.push(`当前综合评分 ${overallTrend.values[0]} 分，尚未形成趋势，建议多参加面试练习。`);
  }

  // 最薄弱维度
  if (weakest) {
    lines.push(`${weakest.name}是当前最需要关注的维度（平均 ${weakest.avg} 分）。${weakest.suggestion}`);
  }

  // 进步最快的维度
  let bestDim = null;
  let bestChange = -Infinity;
  for (const dim of DIMS) {
    const t = dimsTrend[dim.key];
    if (t && t.change > bestChange) {
      bestChange = t.change;
      bestDim = { ...dim, change: t.change };
    }
  }
  if (bestDim && bestChange > 2) {
    lines.push(`${bestDim.label}进步最大（+${bestChange}分），继续保持这个方向。`);
  }

  return lines.join("");
}

export async function getByName(name) {
  return await progressRepository.getByName(name);
}

export function getProgress(reports) {
  if (!reports || reports.length === 0) {
    return null;
  }

  const candidate = reports[0].candidate;

  // 按时间顺序提取各维度分数
  const interviews = reports.map((r) => ({
    session_id: r.session_id,
    created_at: r.created_at,
    target_role: r.candidate.target_role,
    overall_avg: r.overall_avg,
    avg_scores: r.avg_scores,
  }));

  // 计算各维度趋势
  const dimsTrend = {};
  for (const dim of DIMS) {
    dimsTrend[dim.key] = calcTrend(reports.map((r) => r.avg_scores[dim.key]));
  }
  const overallTrend = calcTrend(reports.map((r) => r.overall_avg));

  // 找最薄弱维度（按均值最低）
  let weakest = null;
  let weakestAvg = Infinity;
  for (const dim of DIMS) {
    const dimAvg = avg(reports.map((r) => r.avg_scores[dim.key]));
    if (dimAvg < weakestAvg) {
      weakestAvg = dimAvg;
      weakest = {
        name: dim.label,
        key: dim.key,
        avg: dimAvg,
        trend: dimsTrend[dim.key].direction,
        suggestion: generateSuggestion(dim.key, dimsTrend[dim.key]),
      };
    }
  }

  const summary = generateOverallSummary(overallTrend, dimsTrend, weakest);

  return {
    candidate_name: candidate.name,
    target_role: candidate.target_role,
    total_interviews: reports.length,
    interviews,
    trend: {
      overall: overallTrend,
      score_tech_avg: dimsTrend.score_tech_avg,
      score_logic_avg: dimsTrend.score_logic_avg,
      score_coverage_avg: dimsTrend.score_coverage_avg,
      score_fluency_avg: dimsTrend.score_fluency_avg,
      score_confidence_avg: dimsTrend.score_confidence_avg,
    },
    weakest_dimension: weakest,
    summary,
  };
}
