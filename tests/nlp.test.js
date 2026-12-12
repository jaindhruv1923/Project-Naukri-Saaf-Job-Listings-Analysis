const { describe, it } = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');

global.window = global;

const nlpPath = path.resolve(__dirname, '../06_Chrome_Extension/lib/nlp.js');
const nlpCode = fs.readFileSync(nlpPath, 'utf8');
eval(nlpCode);

const { tokenize, cosineSimilarity, extractSkills, compareSkills, SKILL_DICTIONARY } = window.NaukriSaafNLP;

describe('Naukri Saaf NLP Module Tests', () => {
  describe('tokenize', () => {
    it('returns empty array for empty or null inputs', () => {
      assert.deepStrictEqual(tokenize(''), []);
      assert.deepStrictEqual(tokenize(null), []);
      assert.deepStrictEqual(tokenize(undefined), []);
    });

    it('filters out stopwords and short tokens', () => {
      const tokens = tokenize('a python and sql developer for the team');
      assert.deepStrictEqual(tokens, ['python', 'sql', 'developer']);
    });

    it('handles special characters and preserves valid skill symbols', () => {
      const tokens = tokenize('c++ chart.js scikit-learn');
      assert.ok(tokens.includes('chart.js'));
    });
  });

  describe('cosineSimilarity', () => {
    it('returns 1 for identical tokenized texts', () => {
      const sim = cosineSimilarity('python sql developer', 'python sql developer');
      assert.strictEqual(Math.round(sim * 1000) / 1000, 1);
    });

    it('returns 0 for non-overlapping texts', () => {
      const sim = cosineSimilarity('python pandas', 'java spring');
      assert.strictEqual(sim, 0);
    });

    it('returns 0 for empty or stopwords-only strings', () => {
      assert.strictEqual(cosineSimilarity('', 'hello'), 0);
      assert.strictEqual(cosineSimilarity('the and is', 'in on at'), 0);
    });

    it('calculates partial similarity accurately', () => {
      const sim = cosineSimilarity('python data science analytics', 'python machine learning analytics');
      assert.ok(sim > 0 && sim < 1);
    });
  });

  describe('extractSkills', () => {
    it('extracts canonical skills from text case-insensitively', () => {
      const skills = extractSkills('Looking for a Senior Python Developer with SQL experience.');
      assert.ok(skills.includes('Python'));
      assert.ok(skills.includes('SQL'));
    });

    it('matches multi-word skills like Power BI and Machine Learning', () => {
      const skills = extractSkills('Experience in Power BI and machine learning models required.');
      assert.ok(skills.includes('Power BI'));
      assert.ok(skills.includes('Machine Learning'));
    });

    it('returns empty array when no skills match', () => {
      const skills = extractSkills('Generic text with no technical terms.');
      assert.deepStrictEqual(skills, []);
    });
  });

  describe('compareSkills', () => {
    it('correctly categorizes matched and missing skills', () => {
      const jd = 'Requires Python, SQL, Tableau, and Machine Learning.';
      const resume = 'Skilled in Python, SQL, and Pandas.';
      const res = compareSkills(jd, resume);

      assert.ok(res.jdSkills.includes('Python'));
      assert.ok(res.jdSkills.includes('SQL'));
      assert.ok(res.jdSkills.includes('Tableau'));
      assert.ok(res.jdSkills.includes('Machine Learning'));

      assert.ok(res.have.includes('Python'));
      assert.ok(res.have.includes('SQL'));
      assert.ok(!res.have.includes('Tableau'));

      assert.ok(res.missing.includes('Tableau'));
      assert.ok(res.missing.includes('Machine Learning'));
      assert.ok(!res.missing.includes('Python'));
    });
  });

  describe('SKILL_DICTIONARY structure', () => {
    it('contains expected core canonical skill entries', () => {
      assert.ok('Python' in SKILL_DICTIONARY);
      assert.ok('SQL' in SKILL_DICTIONARY);
      assert.ok(Array.isArray(SKILL_DICTIONARY['Python']));
    });
  });
});
