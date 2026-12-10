import React, { useCallback, useEffect, useState } from 'react';
import { AnswerEvaluation, InterviewQuestion, interviewService, STARStory } from '../services/interviewService';
import { Plus, Wand2, Trash2, CheckCircle, X, MessageSquare } from 'lucide-react';

type StarPart = 'situation' | 'task' | 'action' | 'result';
const STAR_PARTS: StarPart[] = ['situation', 'task', 'action', 'result'];

const FDE_ENTERPRISE_PRESET_ROLE = 'Forward Deployed Engineer (Enterprise AI Agents)';
const FDE_ENTERPRISE_PRESET_JD = [
  'Top-down, factual, concise communication (< 2 min answers; state the answer first, then relevant context).',
  '1) Tool Orchestration & System Integration: Deterministic state machines/routing, resilient idempotent API wrapping, context hygiene.',
  '2) Evaluating Agent Behavior (Evals): Automated pipelines replacing vibe checks, trajectory scoring, production failure-to-regression loops.',
  '3) Ensuring Reliability at Scale: Circuit breakers/error isolation + HITL escalation, deterministic safety gates before DB writes, end-to-end observability.',
  '4) Modeling Costs & Unit Economics: Token/step budgeting, smart model routing by complexity, cost-per-resolved-task ROI + C-level business decomposition & 15-20 min MVP scoping.',
].join('\n');

const ROUND_MODES = [
  { value: 'general', label: 'All-Round Enterprise' },
  { value: 'hr_cto', label: 'HR / CTO Motivation (Top-Down)' },
  { value: 'technical_design', label: 'Technical & Agentic Design (12 Pillars + MVP)' },
  { value: 'business_case', label: 'Business Decomposition (C-Level Case)' },
];

const InterviewPage = () => {
  const [stories, setStories] = useState<STARStory[]>([]);
  const [isGenerating, setIsGenerating] = useState(false);
  const [rawExperience, setRawExperience] = useState('');
  const [showGenerator, setShowGenerator] = useState(false);
  const [generatedStory, setGeneratedStory] = useState<Omit<STARStory, 'id' | 'tags'> | null>(null);
  const [showPractice, setShowPractice] = useState(false);
  const [practiceRole, setPracticeRole] = useState('Senior AI Systems & LLM Platform Engineer');
  const [practiceJD, setPracticeJD] = useState('');
  const [roundType, setRoundType] = useState('general');
  const [questions, setQuestions] = useState<InterviewQuestion[]>([]);
  const [selectedQuestion, setSelectedQuestion] = useState('');
  const [practiceAnswer, setPracticeAnswer] = useState('');
  const [evaluation, setEvaluation] = useState<AnswerEvaluation | null>(null);
  const [isLoadingQ, setIsLoadingQ] = useState(false);
  const [isEvaluating, setIsEvaluating] = useState(false);

  const handleApplyFdePreset = () => {
    setPracticeRole(FDE_ENTERPRISE_PRESET_ROLE);
    setPracticeJD(FDE_ENTERPRISE_PRESET_JD);
    setEvaluation(null);
  };

  const handleGenerateQuestions = async () => {
    setIsLoadingQ(true);
    setEvaluation(null);
    try {
      const qs = await interviewService.generateQuestions({ job_title: practiceRole, job_description: practiceJD, count: 6, round_type: roundType });
      setQuestions(qs);
      if (qs.length && !selectedQuestion) setSelectedQuestion(qs[0].text);
    } catch {
      alert('Failed to generate enterprise interview questions');
    } finally {
      setIsLoadingQ(false);
    }
  };

  const handleEvaluateAnswer = async () => {
    if (!selectedQuestion.trim() || !practiceAnswer.trim()) return;
    setIsEvaluating(true);
    try {
      const res = await interviewService.evaluateAnswer({ question: selectedQuestion, answer: practiceAnswer, job_title: practiceRole, round_type: roundType });
      setEvaluation(res);
    } catch {
      alert('Failed to evaluate answer');
    } finally {
      setIsEvaluating(false);
    }
  };

  const loadStories = useCallback(async () => {
    setStories(await interviewService.getStories());
  }, []);

  useEffect(() => {
    const first = setTimeout(loadStories, 0);
    return () => clearTimeout(first);
  }, [loadStories]);

  const handleGenerate = async () => {
    if (!rawExperience.trim()) return;
    setIsGenerating(true);
    try {
      const result = await interviewService.generateSTAR(rawExperience);
      setGeneratedStory(result);
    } catch {
      alert("Failed to generate STAR case");
    } finally {
      setIsGenerating(false);
    }
  };

  const [showManual, setShowManual] = useState(false);
  const [manualStory, setManualStory] = useState<Omit<STARStory, 'id' | 'tags'>>({
    title: '',
    situation: '',
    task: '',
    action: '',
    result: ''
  });

  const [selectedStory, setSelectedStory] = useState<STARStory | null>(null);

  const handleSaveStory = async (storyData: Omit<STARStory, 'id' | 'tags'>, isAi: boolean) => {
    try {
      await interviewService.saveStory({ ...storyData, tags: [isAi ? 'AI Generated' : 'Manual'] });
      setGeneratedStory(null);
      setRawExperience('');
      setShowGenerator(false);
      setShowManual(false);
      setManualStory({ title: '', situation: '', task: '', action: '', result: '' });
      await loadStories();
    } catch {
      alert("Failed to save STAR case");
    }
  };

  return (
    <div className="animate-fade-in">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 style={{ fontSize: '2rem', fontWeight: 700, marginBottom: '0.5rem' }}>Interview Prep</h1>
          <p style={{ color: 'var(--text-muted)' }}>Train with CBIS and STAR methodology assisted by AI.</p>
        </div>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
          <button className="btn btn-secondary" onClick={() => setShowPractice(!showPractice)}>
            <MessageSquare size={18} /> Enterprise Practice
          </button>
          <button className="btn btn-secondary" onClick={() => setShowManual(true)}>
            <Plus size={18} /> Add Manual Case
          </button>
          <button className="btn btn-primary" onClick={() => setShowGenerator(true)}>
            <Wand2 size={18} /> New AI STAR Case
          </button>
        </div>
      </div>

      {showPractice && (
        <div className="panel" style={{ border: '1px solid rgba(0, 184, 148, 0.35)', marginBottom: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3 style={{ margin: 0 }}>Enterprise AI & Executive Interview Practice</h3>
            <button className="btn btn-secondary" style={{ padding: '4px 8px' }} onClick={() => setShowPractice(false)}><X size={16} /></button>
          </div>
          <div style={{ display: 'grid', gap: '0.8rem' }}>
            <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', alignItems: 'center' }}>
              <select
                value={roundType}
                onChange={e => setRoundType(e.target.value)}
                style={{ flex: '1 1 260px', padding: '0.65rem 0.85rem', borderRadius: '8px', border: '1px solid var(--border)', background: 'rgba(0,0,0,0.25)', color: '#fff' }}
              >
                {ROUND_MODES.map(mode => (
                  <option key={mode.value} value={mode.value}>{mode.label}</option>
                ))}
              </select>
              <button type="button" className="btn btn-secondary" onClick={handleApplyFdePreset}>
                FDE Enterprise Agents Preset
              </button>
            </div>
            <input placeholder="Target role (e.g., Staff AI Engineer — Evals & Guardrails)" value={practiceRole} onChange={e => setPracticeRole(e.target.value)} />
            <textarea
              placeholder="Optional job description or key technical requirements..."
              value={practiceJD}
              onChange={e => setPracticeJD(e.target.value)}
              style={{ height: '72px' }}
            />
            <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
              <button className="btn btn-primary" onClick={handleGenerateQuestions} disabled={isLoadingQ}>
                {isLoadingQ ? 'Generating Questions...' : 'Generate Enterprise Questions'}
              </button>
            </div>
            {questions.length > 0 && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginTop: '0.5rem' }}>
                {questions.map((q, idx) => (
                  <button
                    key={idx}
                    type="button"
                    className="btn btn-secondary"
                    style={{ textAlign: 'left', justifyContent: 'flex-start', borderColor: selectedQuestion === q.text ? 'var(--accent)' : undefined }}
                    onClick={() => { setSelectedQuestion(q.text); setEvaluation(null); }}
                  >
                    <span><strong>[{q.category}]</strong> {q.text} <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>— {q.intent}</span></span>
                  </button>
                ))}
              </div>
            )}
            <textarea
              placeholder="Selected question (or write your own)..."
              value={selectedQuestion}
              onChange={e => setSelectedQuestion(e.target.value)}
              style={{ height: '64px', marginTop: '0.5rem' }}
            />
            <textarea
              placeholder="Draft your Top-Down (BLUF) answer: state the direct answer in sentence 1, then concrete mechanisms/metrics (evals, guardrails, idempotency, observability, routing) in <= 90-120s..."
              value={practiceAnswer}
              onChange={e => setPracticeAnswer(e.target.value)}
              style={{ height: '130px' }}
            />
            <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
              <button className="btn btn-primary" onClick={handleEvaluateAnswer} disabled={isEvaluating || !selectedQuestion.trim() || !practiceAnswer.trim()}>
                {isEvaluating ? 'Evaluating...' : 'Evaluate Answer (Enterprise 2.0 Bar)'}
              </button>
            </div>
            {evaluation && (
              <div style={{ padding: '1rem', borderRadius: 10, border: '1px solid var(--border)', background: 'rgba(255,255,255,0.03)', display: 'grid', gap: '0.75rem' }}>
                <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', alignItems: 'center' }}>
                  <div style={{ fontWeight: 700, fontSize: '1.05rem', color: evaluation.score >= 7 ? '#22c55e' : '#fdcb6e' }}>
                    Score: {evaluation.score} / 10
                  </div>
                  {typeof evaluation.top_down_score === 'number' && (
                    <span style={{ fontSize: '0.8rem', padding: '2px 8px', borderRadius: 6, background: 'rgba(108, 99, 255, 0.18)', border: '1px solid rgba(108, 99, 255, 0.35)' }}>
                      Top-Down Score: {evaluation.top_down_score} / 10
                    </span>
                  )}
                  {typeof evaluation.estimated_spoken_seconds === 'number' && evaluation.estimated_spoken_seconds > 0 && (
                    <span style={{ fontSize: '0.8rem', padding: '2px 8px', borderRadius: 6, background: evaluation.estimated_spoken_seconds <= 120 ? 'rgba(34, 197, 94, 0.15)' : 'rgba(253, 203, 110, 0.15)', border: '1px solid var(--border)' }}>
                      ~{evaluation.estimated_spoken_seconds}s spoken
                    </span>
                  )}
                </div>
                <div><strong>Feedback:</strong> {evaluation.feedback}</div>
                <div><strong>Top-Down Enterprise Rewrite:</strong><p style={{ marginTop: 4, whiteSpace: 'pre-wrap' }}>{evaluation.improved_answer}</p></div>
                {evaluation.tips?.length > 0 && (
                  <ul style={{ margin: '0 0 0 1.2rem' }}>{evaluation.tips.map((t, i) => <li key={i}>{t}</li>)}</ul>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {showManual && (
        <div className="panel" style={{ border: '1px solid var(--border)' }}>
          <h3 style={{ marginBottom: '1.5rem' }}>Create Manual STAR Case</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <input 
              placeholder="Case Title" 
              value={manualStory.title}
              onChange={e => setManualStory({...manualStory, title: e.target.value})}
            />
            {STAR_PARTS.map(part => (
              <textarea 
                key={part}
                placeholder={part.charAt(0).toUpperCase() + part.slice(1)}
                value={manualStory[part]}
                onChange={e => setManualStory({...manualStory, [part]: e.target.value})}
                style={{ height: '80px' }}
              />
            ))}
            <div style={{ display: 'flex', gap: '1rem', justifyContent: 'flex-end', marginTop: '1rem' }}>
              <button className="btn btn-secondary" onClick={() => setShowManual(false)}>Cancel</button>
              <button className="btn btn-primary" onClick={() => handleSaveStory(manualStory, false)}>Save Case</button>
            </div>
          </div>
        </div>
      )}

      {showGenerator && (
        <div className="panel" style={{ border: '1px solid var(--accent)', background: 'rgba(108, 99, 255, 0.05)' }}>
          <h3 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Wand2 size={20} color="var(--accent)" /> AI STAR Case Generator
          </h3>
          {!generatedStory ? (
            <>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
                Paste a raw description of a professional experience or achievement, and the AI will structure it into a STAR story for you.
              </p>
              <textarea 
                value={rawExperience}
                onChange={e => setRawExperience(e.target.value)}
                placeholder="Ex: I managed a team of 5 to migrate our legacy database to Supabase, reducing latency by 40%..."
                style={{ width: '100%', height: '120px', padding: '1rem', background: 'rgba(0,0,0,0.2)', border: '1px solid var(--border)', borderRadius: '12px', color: '#fff', marginBottom: '1rem' }}
              />
              <div style={{ display: 'flex', gap: '1rem', justifyContent: 'flex-end' }}>
                <button className="btn btn-secondary" onClick={() => setShowGenerator(false)}>Cancel</button>
                <button className="btn btn-primary" onClick={handleGenerate} disabled={isGenerating}>
                  {isGenerating ? 'Generating...' : 'Generate STAR Case'}
                </button>
              </div>
            </>
          ) : (
            <div className="animate-fade-in">
              <div style={{ marginBottom: '1.5rem' }}>
                <h4 style={{ color: 'var(--accent)', marginBottom: '0.5rem' }}>{generatedStory.title}</h4>
                <div style={{ display: 'grid', gap: '1rem' }}>
                  {STAR_PARTS.map(part => (
                    <div key={part}>
                      <strong style={{ textTransform: 'capitalize', fontSize: '0.8rem', color: 'var(--text-muted)' }}>{part}</strong>
                      <p style={{ fontSize: '0.95rem', marginTop: '4px' }}>{generatedStory[part]}</p>
                    </div>
                  ))}
                </div>
              </div>
              <div style={{ display: 'flex', gap: '1rem', justifyContent: 'flex-end' }}>
                <button className="btn btn-secondary" onClick={() => setGeneratedStory(null)}>Retry</button>
                <button className="btn btn-primary" onClick={() => handleSaveStory(generatedStory, true)}>
                  <CheckCircle size={18} /> Save to Repository
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(min(320px, 100%), 1fr))', gap: '1.5rem', marginTop: '2rem' }}>
        {stories.map(story => (
          <div key={story.id} className="panel" style={{ marginBottom: 0 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1rem' }}>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 600 }}>{story.title}</h3>
              <button onClick={async () => {
                if(confirm("Delete this case?")) {
                  await interviewService.deleteStory(story.id);
                  loadStories();
                }
              }} className="btn btn-secondary" style={{ padding: '6px', color: 'var(--error)' }}>
                <Trash2 size={16} />
              </button>
            </div>
            <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)', display: '-webkit-box', WebkitLineClamp: 3, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
              {story.situation}
            </p>
            <div style={{ marginTop: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', gap: '4px' }}>
                {(story.tags || []).map(tag => (
                  <span key={tag} style={{ fontSize: '0.7rem', padding: '2px 6px', background: 'rgba(255,255,255,0.05)', borderRadius: '4px' }}>{tag}</span>
                ))}
              </div>
              <button className="btn btn-secondary" style={{ fontSize: '0.8rem' }} onClick={() => setSelectedStory(story)}>View Full Case</button>
            </div>
          </div>
        ))}
      </div>

      {selectedStory && (
        <div className="mobile-modal-overlay" style={{ position: 'fixed', top: 0, left: 0, width: '100%', height: '100%', background: 'rgba(0,0,0,0.8)', backdropFilter: 'blur(8px)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000, padding: '2rem' }} onClick={() => setSelectedStory(null)}>
          <div className="panel animate-scale-in mobile-modal-sheet" style={{ width: '100%', maxWidth: '800px', maxHeight: '90vh', overflowY: 'auto', border: '1px solid var(--border)', boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.5)' }} onClick={e => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '2rem' }}>
              <div>
                <h2 style={{ color: 'var(--accent)', marginBottom: '0.5rem' }}>{selectedStory.title}</h2>
                <div style={{ display: 'flex', gap: '8px' }}>
                  {(selectedStory.tags || []).map(tag => (
                    <span key={tag} style={{ fontSize: '0.75rem', padding: '4px 10px', background: 'rgba(108, 99, 255, 0.1)', color: 'var(--accent)', borderRadius: '6px', border: '1px solid rgba(108, 99, 255, 0.2)' }}>{tag}</span>
                  ))}
                </div>
              </div>
              <button className="btn btn-secondary" onClick={() => setSelectedStory(null)} style={{ padding: '8px' }}><X size={24} /></button>
            </div>

            <div style={{ display: 'grid', gap: '2rem' }}>
              {([
                { key: 'situation', label: 'Situation', color: '#3b82f6' },
                { key: 'task', label: 'Task', color: '#8b5cf6' },
                { key: 'action', label: 'Action', color: '#d946ef' },
                { key: 'result', label: 'Result', color: '#22c55e' }
              ] as { key: StarPart; label: string; color: string }[]).map(part => (
                <div key={part.key} style={{ borderLeft: `4px solid ${part.color}`, paddingLeft: '1.5rem' }}>
                  <h4 style={{ color: part.color, textTransform: 'uppercase', fontSize: '0.75rem', letterSpacing: '1px', marginBottom: '0.5rem', fontWeight: 800 }}>{part.label}</h4>
                  <p style={{ fontSize: '1.05rem', lineHeight: 1.7, color: 'rgba(255,255,255,0.9)' }}>{selectedStory[part.key]}</p>
                </div>
              ))}
            </div>

            <div style={{ marginTop: '3rem', textAlign: 'right' }}>
              <button className="btn btn-primary" onClick={() => setSelectedStory(null)}>Close Case</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default InterviewPage;
