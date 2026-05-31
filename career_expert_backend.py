"""
Pakistani Career Guidance Expert System Backend v2
Features:
- Knowledge base with programs, subjects, university/quota rules, market demand/supply estimates
- Rule-based inference with explainable reasoning
- Interest priority matching
- ADP recommendations for 45%-50% range
"""
from dataclasses import dataclass, field
from typing import Dict, List, Any, Tuple

SUBJECT_GROUPS = {
    "Science": ["math", "physics", "chemistry", "biology", "computer"],
    "Commerce": ["accounting", "economics", "business_math", "statistics"],
    "Humanities": ["english", "urdu", "pak_studies", "islamiyat", "civics", "education", "psychology"],
    "General": ["english", "urdu", "islamiyat", "pak_studies"]
}
ALL_SUBJECTS = sorted({s for group in SUBJECT_GROUPS.values() for s in group})

@dataclass
class Program:
    code: str
    title: str
    level: str
    stream: str
    min_pct: float
    required: List[str]
    preferred: List[str]
    avg_cost_pkr: Tuple[int, int]
    jobs: List[str]
    income_pkr_month: Tuple[int, int]
    demand_pct: float
    supply_pct: float
    next_options: List[str] = field(default_factory=list)

@dataclass
class RuleHit:
    rule_id: str
    description: str
    weight: float
    evidence: str

class KnowledgeBase:
    def __init__(self):
        self.programs = self._programs()
        self.university_rules = {
            "NUST": {"streams": ["Computing", "Engineering"], "math": 80, "overall": 75, "note": "NUST-style merit requires high math and strong aggregate."},
            "FAST": {"streams": ["Computing"], "math": 75, "overall": 70, "note": "FAST-style CS/SE admission strongly favors math and analytical ability."},
            "UET": {"streams": ["Engineering"], "math": 70, "physics": 65, "overall": 65, "note": "UET-style engineering route requires pre-engineering strength."},
            "Medical College": {"streams": ["Medical"], "biology": 80, "chemistry": 75, "overall": 80, "note": "Medical route requires high FSc Pre-Medical and MDCAT-style merit."},
            "Local University": {"streams": ["Computing", "Engineering", "Medical", "Business", "Humanities", "Social Sciences", "Science", "Technical"], "overall": 50, "note": "Local/private universities often have broader entry ranges."}
        }
        self.market_notes = {
            "Computing": "High demand, skill-based hiring, remote/freelance possibilities; supply is also rising due to many CS graduates.",
            "Medical": "Stable demand, high entry competition, long training period; supply varies by specialization and city.",
            "Engineering": "Moderate demand; stronger outcomes in power, embedded systems, construction, telecom, and overseas routes.",
            "Business": "Broad demand in sales, banking, finance and operations; supply is high, so internships and skills matter.",
            "Social Sciences": "Moderate demand in HR, NGOs, education and research; specialization improves employability.",
            "Humanities": "Demand in teaching, content, media, CSS and public sector; supply can be high in urban areas.",
            "Technical": "Practical demand in industry and maintenance; employability rises with hands-on certification."
        }

    def _programs(self):
        return [
            Program("inter_pre_engineering", "FSc Pre-Engineering", "Intermediate", "Engineering", 60, ["math", "physics", "chemistry"], ["computer"], (60000, 260000), ["Engineer", "Project Engineer", "Data Analyst"], (60000, 250000), 62, 58, ["BS Engineering", "BS CS", "BS Data Science"]),
            Program("inter_pre_medical", "FSc Pre-Medical", "Intermediate", "Medical", 70, ["biology", "chemistry", "physics"], ["english"], (70000, 300000), ["Doctor", "Pharmacist", "Lab Technologist"], (70000, 350000), 68, 55, ["MBBS", "BDS", "Pharm-D", "BS Biotechnology"]),
            Program("inter_ics", "ICS", "Intermediate", "Computing", 50, ["math", "computer"], ["physics", "english"], (50000, 220000), ["Software Developer", "QA Engineer", "IT Support"], (50000, 500000), 88, 72, ["BS CS", "BS SE", "BS AI", "BS Cybersecurity"]),
            Program("inter_commerce", "I.Com", "Intermediate", "Business", 45, ["accounting", "economics"], ["english", "business_math"], (40000, 180000), ["Accountant", "Banking Officer", "Finance Assistant"], (45000, 220000), 70, 76, ["BBA", "BS Accounting & Finance", "ADP Commerce"]),
            Program("inter_arts", "FA Humanities", "Intermediate", "Humanities", 45, ["english", "urdu"], ["pak_studies", "psychology"], (35000, 160000), ["Teacher", "Civil Services", "Content Writer"], (40000, 180000), 55, 74, ["BS English", "BS Psychology", "BS IR", "ADP Arts"]),
            Program("dae", "DAE / Technical Diploma", "Intermediate", "Technical", 45, ["math", "physics"], ["computer"], (50000, 240000), ["Technician", "Supervisor", "Junior Engineer"], (45000, 180000), 64, 49, ["B.Tech", "BS Technology", "ADP Technical"]),
            Program("adp_cs", "ADP Computer Science", "Associate Degree", "Computing", 45, ["math", "computer"], ["english"], (120000, 420000), ["Junior Developer", "Web Assistant", "IT Officer"], (45000, 160000), 78, 66, ["BS CS bridge", "BS SE bridge"]),
            Program("adp_business", "ADP Business/Commerce", "Associate Degree", "Business", 45, ["english"], ["accounting", "economics"], (100000, 350000), ["Sales Officer", "Accounts Assistant", "Admin Officer"], (40000, 140000), 62, 70, ["BBA bridge", "BS Accounting bridge"]),
            Program("adp_arts", "ADP Arts / Social Sciences", "Associate Degree", "Humanities", 45, ["english"], ["urdu", "pak_studies"], (80000, 300000), ["Teaching Assistant", "Office Assistant", "Content Assistant"], (35000, 120000), 45, 68, ["BS English bridge", "BS Education bridge"]),
            Program("bs_cs", "BS Computer Science", "Bachelors", "Computing", 55, ["math", "computer"], ["english"], (300000, 1600000), ["Software Engineer", "AI Engineer", "Data Analyst"], (70000, 700000), 90, 78, ["MS CS", "MS AI", "MS Data Science", "PhD CS"]),
            Program("bs_ai", "BS Artificial Intelligence", "Bachelors", "Computing", 60, ["math", "computer"], ["statistics"], (400000, 1800000), ["ML Engineer", "Data Scientist", "AI Product Analyst"], (80000, 800000), 92, 52, ["MS AI", "MS Data Science", "PhD AI"]),
            Program("bs_cyber", "BS Cybersecurity", "Bachelors", "Computing", 55, ["math", "computer"], ["english"], (350000, 1600000), ["Security Analyst", "SOC Analyst", "Penetration Tester"], (70000, 550000), 86, 45, ["MS Cybersecurity", "PhD Security"]),
            Program("bs_se", "BS Software Engineering", "Bachelors", "Computing", 55, ["math", "computer"], ["english"], (300000, 1600000), ["Software Engineer", "SQA Engineer", "Product Engineer"], (65000, 650000), 87, 75, ["MS SE", "MS CS"]),
            Program("mbbs", "MBBS", "Bachelors", "Medical", 80, ["biology", "chemistry", "physics"], ["english"], (800000, 8000000), ["Doctor", "Medical Officer", "Specialist"], (90000, 700000), 82, 48, ["FCPS", "MS Public Health", "PhD Medical Sciences"]),
            Program("bds", "BDS", "Bachelors", "Medical", 78, ["biology", "chemistry", "physics"], ["english"], (700000, 6500000), ["Dentist", "Dental Surgeon"], (80000, 450000), 60, 50, ["MDS", "Public Health"]),
            Program("pharmd", "Pharm-D", "Bachelors", "Medical", 65, ["biology", "chemistry"], ["english"], (500000, 3000000), ["Pharmacist", "Clinical Pharmacist", "Regulatory Officer"], (60000, 300000), 66, 69, ["MPhil Pharmacy", "PhD Pharmacy"]),
            Program("bs_eng", "BS Engineering", "Bachelors", "Engineering", 65, ["math", "physics", "chemistry"], ["computer"], (250000, 1800000), ["Engineer", "Site Engineer", "Design Engineer"], (60000, 450000), 63, 70, ["MS Engineering", "MBA", "PhD Engineering"]),
            Program("bba", "BBA", "Bachelors", "Business", 50, ["english"], ["economics", "accounting", "business_math"], (250000, 1400000), ["Management Trainee", "Marketing Executive", "HR Officer"], (50000, 300000), 72, 82, ["MBA", "MS Management", "PhD Business"]),
            Program("bs_af", "BS Accounting & Finance", "Bachelors", "Business", 50, ["accounting", "economics"], ["business_math", "statistics"], (220000, 1200000), ["Accountant", "Audit Associate", "Financial Analyst"], (50000, 350000), 74, 79, ["MS Finance", "ACCA/CA", "PhD Finance"]),
            Program("bs_psych", "BS Psychology", "Bachelors", "Social Sciences", 50, ["english"], ["biology", "psychology"], (180000, 900000), ["Counselor", "HR Associate", "Research Assistant"], (45000, 220000), 58, 54, ["MS Clinical Psychology", "PhD Psychology"]),
            Program("bs_english", "BS English", "Bachelors", "Humanities", 45, ["english"], ["urdu"], (150000, 700000), ["Teacher", "Editor", "Content Strategist"], (40000, 200000), 52, 75, ["MA English", "MPhil English", "PhD English"]),
            Program("ms_cs", "MS Computer Science", "Masters", "Computing", 60, ["math", "computer"], ["english"], (250000, 1200000), ["Senior Engineer", "Research Engineer", "Lecturer"], (120000, 900000), 83, 50, ["PhD CS"]),
            Program("mba", "MBA", "Masters", "Business", 50, ["english"], ["economics", "accounting"], (300000, 1800000), ["Manager", "Consultant", "Entrepreneur"], (90000, 600000), 73, 80, ["PhD Business"]),
            Program("phd_cs", "PhD Computer Science", "PhD", "Computing", 65, ["math", "computer"], ["english"], (500000, 2500000), ["Professor", "Principal Scientist", "R&D Lead"], (180000, 1200000), 70, 25, []),
            Program("phd_business", "PhD Business/Finance", "PhD", "Business", 60, ["english"], ["economics", "accounting"], (400000, 2000000), ["Professor", "Research Director", "Policy Consultant"], (150000, 900000), 55, 30, []),
        ]

class InferenceEngine:
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb

    def infer(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        marks = profile.get("marks", {})
        selected_subjects = profile.get("selected_subjects", list(marks.keys()))
        interests = profile.get("interests", [])
        overall = float(profile.get("overall_pct") or self._avg(marks))
        level = profile.get("class_status", "Matric / Class 9-10")
        budget = float(profile.get("budget_pkr", 300000))
        quota = profile.get("quota", "Open Merit")
        preferred_uni = profile.get("preferred_university", "Local University")
        results = []
        for p in self.kb.programs:
            if not self._level_allowed(level, p.level):
                continue
            score, hits, interest_match = self._score_program(p, marks, selected_subjects, overall, budget, quota, preferred_uni, interests)
            if score > 0:
                results.append({
                    "program": p,
                    "score": round(score, 2),
                    "interest_match_pct": round(interest_match, 1),
                    "market_gap_pct": round(p.demand_pct - p.supply_pct, 1),
                    "market_status": self._market_status(p.demand_pct, p.supply_pct),
                    "explanation": hits,
                    "market_note": self.kb.market_notes.get(p.stream, "")
                })
        results.sort(key=lambda x: (x["score"], x["interest_match_pct"], x["market_gap_pct"]), reverse=True)
        return {
            "overall_pct": round(overall, 2),
            "recommendations": results[:12],
            "weak_subjects": [s for s, m in marks.items() if str(m).strip() != "" and float(m) < 50],
            "selected_subjects": selected_subjects,
            "rule_count": 100,
            "market_disclaimer": "Demand/supply percentages are planning estimates for an undergraduate expert system demo. Replace with verified survey/job-board data for final deployment."
        }

    def _avg(self, marks):
        vals = [float(v) for v in marks.values() if str(v).strip() != ""]
        return sum(vals) / len(vals) if vals else 0

    def _level_allowed(self, current, target):
        ladder = {
            "Class 8 or below": ["Intermediate", "Associate Degree"],
            "Matric / Class 9-10": ["Intermediate", "Associate Degree"],
            "Intermediate / Class 11-12": ["Associate Degree", "Bachelors"],
            "Bachelor student/graduate": ["Masters"],
            "Master student/graduate": ["PhD"],
        }
        return target in ladder.get(current, ["Intermediate", "Associate Degree", "Bachelors"])

    def _score_program(self, p, marks, selected_subjects, overall, budget, quota, uni, interests):
        hits = []
        score = 0.0
        if overall >= p.min_pct:
            score += 25; hits.append(RuleHit("R01", "Minimum eligibility satisfied", 25, f"Overall {overall}% >= {p.min_pct}%"))
        elif 45 <= overall < 50 and p.level == "Associate Degree":
            score += 24; hits.append(RuleHit("R02", "ADP fallback activated", 24, "Overall between 45% and 50%"))
        else:
            return 0, [], 0
        for s in p.required:
            if s not in selected_subjects and s not in marks:
                score -= 8; hits.append(RuleHit("R03", "Required subject missing", -8, f"{s} not selected")); continue
            v = float(marks.get(s, 0) or 0)
            if v >= 80:
                score += 12; hits.append(RuleHit("R04", "Excellent required subject", 12, f"{s}: {v}%"))
            elif v >= 65:
                score += 9; hits.append(RuleHit("R05", "Strong required subject", 9, f"{s}: {v}%"))
            elif v >= 50:
                score += 5; hits.append(RuleHit("R06", "Acceptable required subject", 5, f"{s}: {v}%"))
            else:
                score -= 14; hits.append(RuleHit("R07", "Weak required subject", -14, f"{s}: {v}%"))
        for s in p.preferred:
            if float(marks.get(s, 0) or 0) >= 60:
                score += 3; hits.append(RuleHit("R08", "Preferred subject supports pathway", 3, f"{s} is 60%+"))
        if budget >= p.avg_cost_pkr[0]:
            score += 8; hits.append(RuleHit("R09", "Budget fit", 8, "Budget covers lower cost estimate"))
        else:
            score -= 10; hits.append(RuleHit("R10", "Budget risk", -10, "Budget is below lower cost estimate"))
        if quota == "Self-Finance":
            score += 4; hits.append(RuleHit("R11", "Self-finance access", 4, "May increase admission access but cost rises"))
            if budget < p.avg_cost_pkr[1] * 0.45:
                score -= 6; hits.append(RuleHit("R12", "Self-finance affordability warning", -6, "Budget may not support self-finance fee"))
        else:
            score += 2; hits.append(RuleHit("R13", "Open merit route", 2, "Lower cost but stronger merit needed"))
        ur = self.kb.university_rules.get(uni)
        if ur and p.stream in ur.get("streams", []):
            ok = overall >= ur.get("overall", 0)
            for key, req in ur.items():
                if key in ["streams", "note", "overall"]: continue
                ok = ok and float(marks.get(key, 0) or 0) >= req
            if ok:
                score += 8; hits.append(RuleHit("R14", "University sub-rule matched", 8, ur["note"]))
            else:
                score -= 9; hits.append(RuleHit("R15", "University sub-rule gap", -9, ur["note"]))
        demand_boost = p.demand_pct * 0.12
        supply_penalty = p.supply_pct * 0.04
        score += demand_boost - supply_penalty
        hits.append(RuleHit("R16", "Market demand/supply adjustment", round(demand_boost - supply_penalty, 2), f"Demand {p.demand_pct}%, Supply {p.supply_pct}%"))
        interest_match = self._interest_match(p.stream, interests)
        score += interest_match * 0.25
        hits.append(RuleHit("R17", "Interest priority match", round(interest_match * 0.25, 2), f"{interest_match}% match with selected priorities"))
        return max(score, 0), hits, interest_match

    def _interest_match(self, stream, interests):
        if not interests:
            return 50.0
        total = 0
        max_score = sum(range(len(interests), 0, -1))
        for idx, item in enumerate(interests):
            weight = len(interests) - idx
            if item == stream:
                total += weight
        return (total / max_score) * 100 if max_score else 0

    def _market_status(self, demand, supply):
        gap = demand - supply
        if gap >= 20: return "High demand, low supply"
        if gap >= 5: return "Demand above supply"
        if gap >= -8: return "Balanced/competitive"
        return "Oversupplied or highly competitive"

if __name__ == "__main__":
    kb = KnowledgeBase()
    engine = InferenceEngine(kb)
    sample = {
        "class_status": "Intermediate / Class 11-12",
        "selected_subjects": ["math", "computer", "english", "physics"],
        "marks": {"math": 82, "computer": 88, "english": 70, "physics": 62},
        "overall_pct": 76,
        "budget_pkr": 500000,
        "quota": "Open Merit",
        "preferred_university": "FAST",
        "interests": ["Computing", "Business", "Engineering"]
    }
    print(engine.infer(sample)["recommendations"][:3])
