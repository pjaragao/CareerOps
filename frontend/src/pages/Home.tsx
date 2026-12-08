import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Megaphone, MessageCircle, Users, Briefcase, UserCircle, ArrowRight, Puzzle, Bot, UserRound, Monitor } from 'lucide-react';
import { automationService, AutomationStatus } from '../services/automationService';
import { linkedinCopilotService as copilot, CopilotPost } from '../services/linkedinCopilotService';
import { jobService, Job } from '../services/jobService';

interface Summary {
  drafts: number;
  scheduled: number;
  engagementPending: number;
  doneToday: number;
  dailyTarget: number;
  toContact: number;
  invitedWeek: number;
  weeklyTarget: number;
  jobs: Record<string, number>;
}

const muted: React.CSSProperties = { color: 'var(--text-muted)', fontSize: '0.9rem' };

const Card = ({ icon, title, value, detail, to, cta }: {
  icon: React.ReactNode; title: string; value: string; detail: string; to: string; cta: string;
}) => (
  <div className="panel" style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--text-muted)' }}>{icon} {title}</div>
    <div style={{ fontSize: '2rem', fontWeight: 700 }}>{value}</div>
    <div style={muted}>{detail}</div>
    <Link to={to} className="btn btn-primary" style={{ alignSelf: 'flex-start', marginTop: 'auto' }}>{cta} <ArrowRight size={15} /></Link>
  </div>
);

const count = (items: { status: string }[], ...statuses: string[]) => items.filter(i => statuses.includes(i.status)).length;

const Home = () => {
  const [s, setS] = useState<Summary | null>(null);
  const [automation, setAutomation] = useState<AutomationStatus | null>(null);
  useEffect(() => {
    automationService.status().then(setAutomation).catch(() => setAutomation(null));   // no token here yet: the card stays out
    Promise.all([
      copilot.listPosts().catch(() => [] as CopilotPost[]),
      copilot.engagementQueue().catch(() => ({ items: [], done_today: 0, daily_target: 10 })),
      copilot.prospects().catch(() => ({ items: [], invited_this_week: 0, weekly_target: 20 })),
      jobService.getJobs('all').catch(() => [] as Job[]),
    ]).then(([posts, eng, pros, jobs]) => {
      const jobCounts: Record<string, number> = {};
      for (const j of jobs || []) jobCounts[j.status] = (jobCounts[j.status] || 0) + 1;
      setS({
        drafts: count(posts, 'draft', 'failed'),
        scheduled: count(posts, 'approved'),
        engagementPending: eng.items.length,
        doneToday: eng.done_today,
        dailyTarget: eng.daily_target,
        toContact: count(pros.items, 'to_contact'),
        invitedWeek: pros.invited_this_week,
        weeklyTarget: pros.weekly_target,
        jobs: jobCounts,
      });
    });
  }, []);

  return (
    <div className="animate-fade-in">
      <div style={{ marginBottom: '1.5rem' }}>
        <h1 style={{ fontSize: '2rem', fontWeight: 700, marginBottom: '0.4rem' }}>Início</h1>
        <p style={muted}>Brasil em português (engenharia, saneamento, dados/IA e finanças); exterior em inglês (AI/LLM systems, dados, backend e finanças corporativas).</p>
      </div>
      {!s ? <p style={muted}>Carregando…</p> : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(min(260px, 100%), 1fr))', gap: '1.2rem' }}>
          {automation && <>
            <Card icon={<Bot size={18} />} title="Aprovar" value={String(automation.counts.proposed || 0)}
              detail={automation.state.halted_lanes.length ? `Parado: ${automation.state.halted_reason}` : 'Vagas, comentários, conexões e quem seguir, esperando você.'}
              to="/automacao" cta="Abrir" />
            <Card icon={<UserRound size={18} />} title="Precisa de você" value={String((automation.counts.needs_user || 0) + (automation.counts.review_docs || 0) + (automation.counts.awaiting_confirm || 0))}
              detail="Perguntas sem resposta, CVs para ler, CAPTCHAs e envios para confirmar."
              to="/automacao?tab=voce" cta="Abrir" />
            {automation.novnc_url && (
              <div className="panel" style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--text-muted)' }}><Monitor size={18} /> Navegador (noVNC)</div>
                <div style={{ fontSize: '1.4rem', fontWeight: 700 }}>{automation.worker_online ? 'Online' : 'Offline'}</div>
                <div style={muted}>Acesso direto sem senha VNC na rede local ou Tailscale para resolver CAPTCHA/login.</div>
                <a href={automation.novnc_url} target="_blank" rel="noreferrer" className="btn btn-secondary" style={{ alignSelf: 'flex-start', marginTop: 'auto' }}>
                  Abrir navegador <ArrowRight size={15} />
                </a>
              </div>
            )}
          </>}
          <Card icon={<Megaphone size={18} />} title="Posts para revisar" value={String(s.drafts)}
            detail={`${s.scheduled} aprovado(s) aguardando publicação. Meta: 3 por semana (2 EN, 1 PT).`}
            to="/linkedin-copilot" cta={s.drafts ? 'Revisar rascunhos' : 'Gerar rascunhos'} />
          <Card icon={<MessageCircle size={18} />} title="Comentários hoje" value={`${s.doneToday}/${s.dailyTarget}`}
            detail={`${s.engagementPending} post(s) na fila com comentário rascunhado.`}
            to="/linkedin-copilot?tab=engagement" cta="Abrir fila" />
          <Card icon={<Users size={18} />} title="Convites na semana" value={`${s.invitedWeek}/${s.weeklyTarget}`}
            detail={`${s.toContact} pessoa(s) com nota pronta para convidar.`}
            to="/linkedin-copilot?tab=prospects" cta="Abrir prospecção" />
          <Card icon={<Briefcase size={18} />} title="Candidaturas em andamento" value={String((s.jobs.applied || 0) + (s.jobs.interviewing || 0))}
            detail={`${s.jobs.interviewing || 0} em entrevista · ${(s.jobs.new || 0) + (s.jobs.scraped || 0)} vaga(s) para avaliar.`}
            to="/vagas" cta="Ver vagas" />
          <Card icon={<UserCircle size={18} />} title="Perfil do LinkedIn" value="EN + PT"
            detail="Textos prontos para o perfil principal (Brasil) e o perfil em inglês (exterior)."
            to="/perfil?tab=linkedin" cta="Ver textos" />
          <Card icon={<Puzzle size={18} />} title="Extensão" value="Chrome / Edge"
            detail="Painel do perfil no LinkedIn, importação de vagas e envio ao Copilot."
            to="/configuracoes?tab=extensao" cta="Instalar" />
        </div>
      )}
    </div>
  );
};

export default Home;
