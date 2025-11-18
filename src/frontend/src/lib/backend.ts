// Integração com backend FastAPI.
// Faz o fetch das rotas /transcricoes e normaliza para o tipo Transcript usado na UI.

export type BackendTranscricao = {
  _id: string;
  status?: string;
  nota?: number; // 0-10
  texto?: string;
  resumo?: string;
  modelo?: string;
  tipo?: string;
  duracao_segundos?: number;
  confianca_media?: number;
  segmentos?: number;
  criadoEm?: string;
  atualizadoEm?: string;
  origem?: string;
};

export type Transcript = {
  id: string;
  protocolo: string;
  cliente: string;
  telefone: string;
  criadoEm: string;
  duracaoSeg: number;
  sentimento: 'positivo' | 'neutro' | 'negativo';
  resumo: string;
  tags: string[];
  scoreQualidade: number; // 0..100 (derivado de nota)
  canal: 'voz' | 'chat';
  agente: string;
  transcricao: string[]; // Lista de turnos (aqui 1 bloco único)
};

const API_BASE = (import.meta as any).env?.VITE_API_URL || 'http://127.0.0.1:8000';

function notaToSent(nota?: number): 'positivo' | 'neutro' | 'negativo' {
  if (typeof nota !== 'number') return 'neutro';
  if (nota >= 7.0) return 'positivo';
  if (nota >= 5.0) return 'neutro';
  return 'negativo';
}

function mapDoc(doc: BackendTranscricao): Transcript {
  const nota = doc.nota;
  return {
    id: doc._id,
    protocolo: doc._id,
    cliente: '—', // Placeholder até existir metadado real
    telefone: '',
    criadoEm: doc.criadoEm || new Date().toISOString(),
    duracaoSeg: Math.round(doc.duracao_segundos || 0),
    sentimento: notaToSent(nota),
    resumo: doc.resumo || (doc.texto ? (doc.texto.length > 180 ? doc.texto.slice(0, 180) + '…' : doc.texto) : ''),
    tags: [],
    scoreQualidade: typeof nota === 'number' ? Math.round((nota / 10) * 100) : 0,
    canal: 'voz',
    agente: '—',
    transcricao: doc.texto ? [doc.texto] : [],
  };
}

export async function listTranscricoes(params: { page?: number; pageSize?: number; query?: string } = {}) {
  const { page = 1, pageSize = 10, query } = params;
  const url = new URL(API_BASE + '/transcricoes');
  url.searchParams.set('page', String(page));
  url.searchParams.set('page_size', String(pageSize));
  if (query) url.searchParams.set('q', query);
  const resp = await fetch(url.toString());
  if (!resp.ok) throw new Error('Falha ao listar transcrições');
  const data = await resp.json();
  const items: Transcript[] = (data.items || []).map(mapDoc);
  return { items, total: data.total || items.length };
}

export async function getTranscricao(id: string): Promise<Transcript | undefined> {
  const resp = await fetch(API_BASE + '/transcricoes/' + id);
  if (resp.status === 404) return undefined;
  if (!resp.ok) throw new Error('Falha ao obter transcrição');
  const doc = await resp.json();
  return mapDoc(doc);
}

// Mock KPI/series (mantidos até backend fornecer endpoints específicos)
export async function getKpis() {
  return {
    kpis: [
      { label: 'Avaliação ≤4', value: '0', hint: 'Péssima' },
      { label: 'Nota média', value: '—', hint: 'Aguardando dados' },
      { label: 'Processadas', value: '—', hint: 'Transcrições' },
      { label: 'Em fila', value: '—', hint: 'Status' },
      { label: 'Avaliadas', value: '—', hint: 'NLP' },
      { label: 'Positivas %', value: '—', hint: 'Sentimento' },
    ],
  };
}

export async function getSeries() {
  return {
    byMonth: [],
    sentiment: [
      { name: 'Positivo', value: 0, color: '#22C55E' },
      { name: 'Neutro', value: 0, color: '#F59E0B' },
      { name: 'Negativo', value: 0, color: '#EF4444' },
    ],
    byWeek: [],
    avaliacoes: [],
  };
}
