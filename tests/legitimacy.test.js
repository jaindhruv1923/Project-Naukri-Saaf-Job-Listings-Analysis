const { evaluateListing, computeRiskScore, verdict, buildSearchLinks, MODEL_WEIGHTS } = require("../06_Chrome_Extension/lib/legitimacy.js");

describe("Legitimacy Scorer Tests", () => {
  beforeEach(() => {
    global.window = {};
  });

  test("MODEL_WEIGHTS should be defined and contain essential keys", () => {
    expect(MODEL_WEIGHTS).toBeDefined();
    expect(MODEL_WEIGHTS.days_live).toBe(0.0984);
    expect(MODEL_WEIGHTS.company_data_completeness_score).toBe(0.0477);
  });

  test("evaluateListing should correctly analyze job description and return signals", () => {
    const sampleJob = {
      title: "Software Engineer",
      company: "Acme Corp",
      description: "We are looking for an experienced Software Engineer with 3-5 years of experience in Bangalore. Salary is 10-20 LPA. Apply now via our portal."
    };
    const signals = evaluateListing(sampleJob, "");
    expect(Array.isArray(signals)).toBe(true);
    expect(signals.length).toBeGreaterThan(0);

    const companySignal = signals.find(s => s.key === "company_data_completeness_score");
    expect(companySignal).toBeDefined();
    expect(companySignal.status).toBe("good");

    const salarySignal = signals.find(s => s.key === "salary_disclosed_num");
    expect(salarySignal).toBeDefined();
    expect(salarySignal.status).toBe("good");
  });

  test("computeRiskScore should calculate risk and coverage percentages accurately", () => {
    const sampleSignals = [
      { key: "days_live", weight: 0.1, status: "good" },
      { key: "salary_disclosed_num", weight: 0.1, status: "bad" },
      { key: "portal_ghost_baseline", weight: 0.1, status: "manual" }
    ];
    const { riskPct, coveragePct } = computeRiskScore(sampleSignals);
    expect(riskPct).toBe(50);
    expect(coveragePct).toBe(20);
  });

  test("verdict should return correct labels based on risk and coverage", () => {
    expect(verdict(10, 40).label).toBe("Looks genuine");
    expect(verdict(50, 40).label).toBe("Likely ghost / low-quality");
    expect(verdict(30, 40).label).toBe("Suspect — verify before investing time");
    expect(verdict(50, 20).label).toBe("Insufficient data");
  });

  test("buildSearchLinks should generate proper search URLs", () => {
    const sampleJob = { company: "TestCo", title: "Dev" };
    const links = buildSearchLinks(sampleJob);
    expect(links.glassdoorReviews).toContain("TestCo");
    expect(links.linkedinCompany).toContain("TestCo");
  });
});
