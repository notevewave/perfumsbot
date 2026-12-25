import { useEffect, useMemo, useRef, useState } from 'react';
import {
  ArrowLeft, ArrowRight, BookOpen, Bookmark, Check, ChevronRight,
  Droplets, Heart, Leaf, NotebookPen, Package, Search, SlidersHorizontal,
  Sparkles, Star, Trash2, UserRound, X, Pencil, ArrowLeftRight
} from 'lucide-react';

type Perfume = {
  id: number; name: string; brand: string; release_year: number | null;
  concentration: string | null; family: string | null; image_url: string | null;
  popularity_rank: number | null; pulse_rank?: number | null; rating: number | null; vote_count: number | null;
};
type Note = {
  id: number; name: string; name_ru: string | null; category: string | null;
  smell: string | null; smell_ru?: string | null; category_ru?: string | null; image_url?: string | null; pyramid: string; position: number;
};
type Observation = { source: string; rating_count: number | null; rating_value: number | null; rating_scale: number | null; review_count: number | null };
const sourceLabels: Record<string, string> = { goldapple: 'Золотое Яблоко', fragrantica_snapshot: 'Fragrantica (архив)', randewoo: 'Randewoo' };
const genderLabels: Record<string, string> = { men: 'Мужские', women: 'Женские', unisex: 'Унисекс' };
type Detail = Perfume & {
  description: string | null; description_ru: string | null; family_ru: string | null; secondary_family: string | null; secondary_family_ru: string | null; perfumers: string | null;
  gender: string | null; accords: { id: number; name_ru: string }[]; market_observations: Observation[];
  notes: Note[]; is_favorite: boolean; collection_status: CollectionStatus | null;
};
type NoteDetail = {
  id: number; name: string; name_ru: string | null; smell: string | null; smell_ru?: string | null;
  category: string | null; category_ru?: string | null; origin: string | null; aliases: string | null;
  image_url: string | null; related_perfumes?: Perfume[];
};
type Brand = { id: number; name: string; perfume_count: number };
type SearchResult = { total: number; items: Perfume[]; offset: number; limit: number; sort: string };
type CollectionStatus = 'owned' | 'tried' | 'wishlist';
type CollectionItem = Perfume & { status: CollectionStatus };
type JournalEntry = {
  id: number; perfume_id: number; impression: string; personal_rating: number | null;
  longevity: number | null; sillage: number | null; season: string | null;
  occasion: string | null; worn_on: string | null; created_at: string;
  perfume_name: string; brand: string; image_url: string | null;
};
type Profile = { mode: string; favorites_count: number; collection_count: number; journal_count: number };
type FilterOptions = { concentrations: string[]; families: string[] };
type SimilarPerfume = Perfume & { similarity_score: number; evidence_coverage: number; note_similarity: number; candidate_note_similarity: number; matched_note_count: number; source_note_count: number; candidate_note_count: number; matched_notes: string[]; relation_label: string };
type Tab = 'catalog' | 'notes' | 'favorites' | 'profile';
type ProfileTab = 'collection' | 'journal';

const pageSize = 12;
const concentrationLabels: Record<string, string> = {
  'eau-de-parfum': 'Парфюмерная вода (EDP)',
  'eau-de-toilette': 'Туалетная вода (EDT)',
  'eau-de-cologne': 'Одеколон (EDC)',
  'extrait-de-parfum': 'Экстракт духов',
  'extrait': 'Экстракт духов',
  'parfum': 'Духи (Parfum)',
  'elixir': 'Эликсир',
  'eau-fraiche': 'Освежающая вода',
  'edc': 'Одеколон (EDC)',
  'edt': 'Туалетная вода (EDT)',
  'edp': 'Парфюмерная вода (EDP)',
  'pure-parfum': 'Духи (Parfum)',
};
const concentrationLabel = (value: string | null | undefined) => value ? (concentrationLabels[value.trim().toLowerCase().replace(/[_\s]+/g, '-')] || value) : '';
const concentrationRank: Record<string, number> = {
  'eau-fraiche': -1,
  'eau-de-cologne': 0, 'edc': 0,
  'eau-de-toilette': 1, 'edt': 1,
  'eau-de-parfum': 2, 'edp': 2,
  'parfum': 3, 'pure-parfum': 3,
  'extrait': 4, 'extrait-de-parfum': 4,
  'elixir': 5,
};
const normalizeConcentration = (value: string) => value.trim().toLowerCase().replace(/[_\s]+/g, '-');
type TelegramWebApp = {
  initData?: string;
  ready?: () => void;
  expand?: () => void;
};

const getTelegramWebApp = () =>
  (window as Window & { Telegram?: { WebApp?: TelegramWebApp } }).Telegram?.WebApp;

const api = async <T,>(path: string, init: RequestInit = {}, signal?: AbortSignal): Promise<T> => {
  const headers = new Headers(init.headers || {});
  if (init.body && !headers.has('Content-Type')) headers.set('Content-Type', 'application/json');
  const target = new URL(path, window.location.href);
  const initData = getTelegramWebApp()?.initData;
  const telegramRequest = initData && target.origin === window.location.origin && target.pathname.startsWith('/api/');
  if (telegramRequest) headers.set('X-Telegram-Init-Data', initData);
  const res = await fetch(path, { ...init, headers, signal, redirect: telegramRequest ? 'error' : init.redirect });
  if (!res.ok) {
    let message = `Ошибка API (${res.status})`;
    try { const data = await res.json(); message = data.detail || message; } catch { /* response may not be JSON */ }
    throw new Error(message);
  }
  if (res.status === 204) return undefined as T;
  return await res.json() as T;
};

function Bottle({ url, name }: { url?: string | null; name: string }) {
  const [broken, setBroken] = useState(false);
  useEffect(() => setBroken(false), [url]);
  if (url?.startsWith('https://fimgs.net/') && !broken) {
    return <div className="bottle image bottle-white"><img src={url} alt={`Флакон ${name}`} loading="lazy" referrerPolicy="no-referrer" onError={() => setBroken(true)} /></div>;
  }
  return <div className="bottle placeholder" aria-label="Фото пока не добавлено">
    <div className="cap" /><div className="glass"><div className="glass-label">PARFUM</div></div>
    <span className="no-photo">Фото пока нет</span>
  </div>;
}

function PerfumeCard({ perfume, favorite, onOpen, onFavorite }: {
  perfume: Perfume; favorite: boolean; onOpen: () => void; onFavorite: () => void;
}) {
  return <div className="perfume-card-wrap">
    <button className="perfume-card" onClick={onOpen}>
      <Bottle url={perfume.image_url} name={`${perfume.brand} ${perfume.name}`} />
      <div className="perfume-meta">
        <span className="perfume-brand">{perfume.brand}</span>
        <strong>{perfume.name}</strong>
        <span>{[concentrationLabel(perfume.concentration), perfume.release_year].filter(Boolean).join(' · ') || perfume.family || 'Парфюмерия'}</span>
        {perfume.rating != null && <div className="catalog-rating" aria-label="Оценка Fragrantica">
          <Star size={12} fill="currentColor" /> {perfume.rating.toLocaleString('ru-RU')}/5
        </div>}
      </div>
      <ChevronRight className="card-chevron" size={15} />
    </button>
    <button className={`card-favorite ${favorite ? 'is-favorite' : ''}`} onClick={e => { e.stopPropagation(); onFavorite(); }} aria-label={favorite ? 'Убрать из избранного' : 'Добавить в избранное'}>
      <Heart size={17} fill={favorite ? 'currentColor' : 'none'} />
    </button>
  </div>;
}

function App() {
  const [query, setQuery] = useState('');
  const [debounced, setDebounced] = useState('');
  const [result, setResult] = useState<SearchResult>({ items: [], total: 0, offset: 0, limit: pageSize, sort: 'popular' });
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [detail, setDetail] = useState<Detail | null>(null);
  const [note, setNote] = useState<NoteDetail | null>(null);
  const [brands, setBrands] = useState<Brand[]>([]);
  const [filterOptions, setFilterOptions] = useState<FilterOptions>({ concentrations: [], families: [] });
  const [brandId, setBrandId] = useState<number | null>(null);
  const [concentration, setConcentration] = useState('');
  const [family, setFamily] = useState('');
  const [gender, setGender] = useState('');
  const [minRatings, setMinRatings] = useState('');
  const activeCard = useRef<AbortController | null>(null);
  const [selectedNotes, setSelectedNotes] = useState<{ id: number; name: string }[]>([]);
  const [noteMatch, setNoteMatch] = useState<'all' | 'any'>('all');
  const [noteSearch, setNoteSearch] = useState('');
  const [noteOptions, setNoteOptions] = useState<NoteDetail[]>([]);
  const [filtersOpen, setFiltersOpen] = useState(false);
  const [tab, setTab] = useState<Tab>('catalog');
  const [profileTab, setProfileTab] = useState<ProfileTab>('collection');
  const [sort, setSort] = useState('popular');
  const [dark, setDark] = useState(() => {
    try { return localStorage.getItem('perfume-theme') === 'dark'; }
    catch { return false; }
  });
  const orderedConcentrations = useMemo(() => {
    const values = [...new Set(filterOptions.concentrations)];
    return values.sort((a, b) => {
      const aKey = normalizeConcentration(a);
      const bKey = normalizeConcentration(b);
      const aRank = concentrationRank[aKey] ?? 99;
      const bRank = concentrationRank[bKey] ?? 99;
      return aRank - bRank || a.localeCompare(b, 'ru');
    });
  }, [filterOptions.concentrations]);
  const [favorites, setFavorites] = useState<Perfume[]>([]);
  const [collection, setCollection] = useState<CollectionItem[]>([]);
  const [journal, setJournal] = useState<JournalEntry[]>([]);
  const [profile, setProfile] = useState<Profile>({ mode: 'loading', favorites_count: 0, collection_count: 0, journal_count: 0 });
  const [journalText, setJournalText] = useState('');
  const [journalRating, setJournalRating] = useState('');
  const [journalLongevity, setJournalLongevity] = useState('');
  const [journalSillage, setJournalSillage] = useState('');
  const [journalSeason, setJournalSeason] = useState('');
  const [journalOccasion, setJournalOccasion] = useState('');
  const [journalDate, setJournalDate] = useState(new Date().toISOString().slice(0, 10));
  const [savingJournal, setSavingJournal] = useState(false);
  const [editingJournalId, setEditingJournalId] = useState<number | null>(null);
  const [similarPerfumes, setSimilarPerfumes] = useState<SimilarPerfume[]>([]);
  const [similarMessage, setSimilarMessage] = useState('');
  const [similarTotal, setSimilarTotal] = useState(0);
  const [loadingMoreSimilar, setLoadingMoreSimilar] = useState(false);
  const [showAllSimilar, setShowAllSimilar] = useState(false);
  const [profileError, setProfileError] = useState('');

  const favoriteIds = useMemo(() => new Set(favorites.map(item => item.id)), [favorites]);

  useEffect(() => {
    const timeout = window.setTimeout(() => setDebounced(query.trim()), 110);
    return () => window.clearTimeout(timeout);
  }, [query]);

  useEffect(() => { setOffset(0); }, [debounced, brandId, concentration, family, gender, minRatings, selectedNotes, noteMatch, sort]);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    try { localStorage.setItem('perfume-theme', dark ? 'dark' : 'light'); }
    catch { /* storage may be unavailable */ }
    const webApp = getTelegramWebApp();
    webApp?.ready?.(); webApp?.expand?.();
  }, [dark]);

  useEffect(() => {
    const ctrl = new AbortController();
    setLoading(true); setError('');
    const params = new URLSearchParams({ q: debounced, limit: `${pageSize}`, offset: `${offset}`, sort });
    if (brandId) params.set('brand_id', String(brandId));
    if (selectedNotes.length) params.set('note_ids', selectedNotes.map(n => n.id).join(','));
    params.set('note_match', noteMatch);
    if (concentration) params.set('concentration', concentration);
    if (family) params.set('family', family);
    if (gender) params.set('gender', gender);
    if (minRatings) params.set('min_ratings', minRatings);
    api<SearchResult>(`/api/perfumes?${params.toString()}`, {}, ctrl.signal)
      .then(setResult)
      .catch(e => { if (e.name !== 'AbortError') setError('Не удалось загрузить каталог. Проверь FastAPI.'); })
      .finally(() => { if (!ctrl.signal.aborted) setLoading(false); });
    return () => ctrl.abort();
  }, [debounced, offset, brandId, selectedNotes, noteMatch, concentration, family, gender, minRatings, sort]);

  useEffect(() => {
    api<{ items: Brand[] }>('/api/brands?limit=5000').then(r => setBrands(r.items)).catch(() => {});
    api<FilterOptions>('/api/filter-options').then(setFilterOptions).catch(() => {});
    refreshProfile().catch(() => {});
  }, []);

  useEffect(() => {
    if (!filtersOpen && tab !== 'notes') return;
    const ctrl = new AbortController();
    api<{ items: NoteDetail[] }>(`/api/notes?q=${encodeURIComponent(noteSearch)}&limit=500`, {}, ctrl.signal)
      .then(r => setNoteOptions(r.items)).catch(() => {});
    return () => ctrl.abort();
  }, [filtersOpen, noteSearch, tab]);

  async function refreshProfile() {
    const [profileData, favoriteData, collectionData, journalData] = await Promise.all([
      api<Profile>('/api/profile'), api<{ items: Perfume[] }>('/api/favorites'),
      api<{ items: CollectionItem[] }>('/api/collection'), api<{ items: JournalEntry[] }>('/api/journal'),
    ]);
    setProfile(profileData); setFavorites(favoriteData.items); setCollection(collectionData.items); setJournal(journalData.items);
  }

  const openPerfume = async (id: number) => {
    activeCard.current?.abort();
    const ctrl = new AbortController();
    activeCard.current = ctrl;
    try {
      const data = await api<Detail>(`/api/perfumes/${id}`, {}, ctrl.signal);
      setDetail(data); setSimilarTotal(0); setLoadingMoreSimilar(false); setNote(null); setSimilarPerfumes([]); setSimilarMessage('Ищем похожие ароматы…'); setShowAllSimilar(false); setEditingJournalId(null); setJournalText(''); setJournalRating(''); setJournalLongevity('');
      setJournalSillage(''); setJournalSeason(''); setJournalOccasion(''); setJournalDate(new Date().toISOString().slice(0, 10));
      try {
        const page = await api<{ items: SimilarPerfume[]; total: number; message?: string }>(
          `/api/perfumes/${id}/similar?limit=3`, {}, ctrl.signal);
        setSimilarPerfumes(page.items); setSimilarTotal(page.total); setSimilarMessage(page.message || '');
      } catch {
        if (!ctrl.signal.aborted) setSimilarMessage('Не удалось загрузить похожие ароматы.');
      }
    } catch { if (!ctrl.signal.aborted) setError('Карточка аромата не загрузилась.'); }
  };

  const loadMoreSimilar = async () => {
    const ctrl = activeCard.current;
    if (!detail || !ctrl || ctrl.signal.aborted || loadingMoreSimilar) return;
    setLoadingMoreSimilar(true);
    setSimilarMessage('');
    try {
      const path = `/api/perfumes/${detail.id}/similar?limit=30&offset=${similarPerfumes.length}`;
      const page = await api<{ items: SimilarPerfume[]; total: number }>(path, {}, ctrl.signal);
      setSimilarPerfumes(prev => [...prev, ...page.items]);
      setSimilarTotal(page.total);
    } catch {
      if (!ctrl.signal.aborted) setSimilarMessage('Не удалось загрузить следующую страницу.');
    } finally {
      if (!ctrl.signal.aborted) setLoadingMoreSimilar(false);
    }
  };

  const openNote = async (id: number) => {
    try { setNote(await api<NoteDetail>(`/api/notes/${id}`)); setDetail(null); }
    catch { setError('Описание ноты не загрузилось.'); }
  };

  const toggleFavorite = async (id: number) => {
    try {
      if (favoriteIds.has(id)) await api(`/api/favorites/${id}`, { method: 'DELETE' });
      else await api(`/api/favorites/${id}`, { method: 'PUT' });
      await refreshProfile();
      if (detail?.id === id) setDetail({ ...detail, is_favorite: !favoriteIds.has(id) });
    } catch { setProfileError('Не удалось обновить избранное.'); }
  };

  const setCollectionStatus = async (id: number, status: CollectionStatus | '') => {
    try {
      if (!status) await api(`/api/collection/${id}`, { method: 'DELETE' });
      else await api(`/api/collection/${id}`, { method: 'PUT', body: JSON.stringify({ status }) });
      await refreshProfile();
      if (detail?.id === id) setDetail({ ...detail, collection_status: status || null });
    } catch { setProfileError('Не удалось обновить коллекцию.'); }
  };

  const saveJournal = async () => {
    if (!detail || !journalText.trim()) return;
    setSavingJournal(true); setProfileError('');
    const payload = {
      perfume_id: detail.id, impression: journalText.trim(),
      personal_rating: journalRating ? Number(journalRating) : null,
      longevity: journalLongevity ? Number(journalLongevity) : null,
      sillage: journalSillage ? Number(journalSillage) : null,
      season: journalSeason || null, occasion: journalOccasion || null, worn_on: journalDate || null,
    };
    try {
      if (editingJournalId) {
        await api(`/api/journal/${editingJournalId}`, { method: 'PUT', body: JSON.stringify(payload) });
        setProfileError('Запись обновлена.');
      } else {
        await api('/api/journal', { method: 'POST', body: JSON.stringify(payload) });
        setProfileError('Новая запись добавлена в дневник.');
      }
      setEditingJournalId(null); setJournalText(''); setJournalRating(''); setJournalLongevity('');
      setJournalSillage(''); setJournalSeason(''); setJournalOccasion(''); setJournalDate(new Date().toISOString().slice(0, 10));
      await refreshProfile();
    } catch { setProfileError('Не удалось сохранить запись.'); }
    finally { setSavingJournal(false); }
  };

  const startEditJournal = async (entry: JournalEntry) => {
    await openPerfume(entry.perfume_id);
    setEditingJournalId(entry.id);
    setJournalText(entry.impression);
    setJournalRating(entry.personal_rating ? String(entry.personal_rating) : '');
    setJournalLongevity(entry.longevity ? String(entry.longevity) : '');
    setJournalSillage(entry.sillage ? String(entry.sillage) : '');
    setJournalSeason(entry.season || '');
    setJournalOccasion(entry.occasion || '');
    setJournalDate(entry.worn_on || (entry.created_at ? entry.created_at.slice(0, 10) : new Date().toISOString().slice(0, 10)));
  };

  const cancelJournalEdit = () => {
    setEditingJournalId(null); setJournalText(''); setJournalRating(''); setJournalLongevity('');
    setJournalSillage(''); setJournalSeason(''); setJournalOccasion(''); setJournalDate(new Date().toISOString().slice(0, 10));
  };

  const deleteJournal = async (id: number) => {
    if (!window.confirm('Удалить эту запись из дневника?')) return;
    try { await api(`/api/journal/${id}`, { method: 'DELETE' }); await refreshProfile(); }
    catch { setProfileError('Не удалось удалить запись.'); }
  };

  const clearFilters = () => { setBrandId(null); setConcentration(''); setFamily(''); setGender(''); setMinRatings(''); setSelectedNotes([]); setNoteMatch('all'); };
  const closePanels = () => { activeCard.current?.abort(); setNote(null); setDetail(null); setFiltersOpen(false); setShowAllSimilar(false); };
  const activeFilterCount = [brandId, concentration, family, gender, minRatings].filter(Boolean).length + (selectedNotes.length ? 1 : 0);

  const renderCards = (items: Perfume[]) => <div className="cards">{items.map(p =>
    <PerfumeCard key={p.id} perfume={p} favorite={favoriteIds.has(p.id)} onOpen={() => openPerfume(p.id)} onFavorite={() => toggleFavorite(p.id)} />
  )}</div>;

  return <main className="app">
    <header className="topbar">
      <div className="brand-lockup"><div className="brand-mark"><Droplets size={20} strokeWidth={1.7} /></div><div><strong>PARFUME</strong><span>Discover your signature</span></div></div>
      <button className="theme-toggle" onClick={() => setDark(current => {
        const next = !current;
        try { localStorage.setItem('perfume-theme', next ? 'dark' : 'light'); } catch { /* storage may be unavailable */ }
        return next;
      })} aria-label="Сменить тему">{dark ? '☀' : '☾'}</button>
    </header>

    {tab === 'catalog' && <>
      <section className="hero">
        <div className="eyebrow"><Sparkles size={14} /> YOUR FRAGRANCE UNIVERSE</div>
        <h1>Найди аромат,<br /><em>который твой.</em></h1>
        <p>Исследуй ноты, открывай новые парфюмы и собирай собственную коллекцию.</p>
      </section>
      <div className="search-area">
        <div className="search-field"><Search size={20} /><input aria-label="Поиск ароматов" value={query} onChange={e => setQuery(e.target.value)} placeholder="Аромат или бренд" />{query && <button onClick={() => setQuery('')} aria-label="Очистить поиск"><X size={18} /></button>}</div>
        <button className={`filter-button ${filtersOpen ? 'active' : ''}`} onClick={() => setFiltersOpen(v => !v)} aria-label="Фильтры"><SlidersHorizontal size={20} />{activeFilterCount > 0 && <span>{activeFilterCount}</span>}</button>
      </div>
      {activeFilterCount > 0 && <div className="active-filters">
        {brandId && <button onClick={() => setBrandId(null)}>Бренд: {brands.find(b => b.id === brandId)?.name} ×</button>}
        {concentration && <button onClick={() => setConcentration('')}>{concentrationLabel(concentration)} ×</button>}
        {family && <button onClick={() => setFamily('')}>{family} ×</button>}
        {gender && <button onClick={() => setGender('')}>{genderLabels[gender]} ×</button>}
        {minRatings && <button onClick={() => setMinRatings('')}>Fragrantica · от {minRatings} оценок ×</button>}
        {selectedNotes.map(n => <button key={n.id} onClick={() => setSelectedNotes(prev => prev.filter(x => x.id !== n.id))}>Нота: {n.name} ×</button>)}
        <button onClick={clearFilters}>Сбросить всё</button>
      </div>}
      {filtersOpen && <section className="filters">
        <div className="filter-grid">
          <label><span className="section-title">Бренд</span><select value={brandId ?? ''} onChange={e => setBrandId(e.target.value ? Number(e.target.value) : null)}><option value="">Все бренды</option>{brands.map(b => <option key={b.id} value={b.id}>{b.name} ({b.perfume_count})</option>)}</select></label>
          {orderedConcentrations.length > 0 && <label><span className="section-title">Концентрация</span><select value={concentration} onChange={e => setConcentration(e.target.value)}><option value="">Любая концентрация</option>{orderedConcentrations.map(c => <option key={c} value={c}>{concentrationLabel(c)}</option>)}</select></label>}
          {filterOptions.families.length > 0 && <label><span className="section-title">Семейство</span><select value={family} onChange={e => setFamily(e.target.value)}><option value="">Все семейства</option>{filterOptions.families.map(f => <option key={f} value={f}>{f}</option>)}</select></label>}
          <label><span className="section-title">Для кого</span><select value={gender} onChange={e => setGender(e.target.value)}><option value="">Все ароматы</option>{Object.entries(genderLabels).map(([id, label]) => <option key={id} value={id}>{label}</option>)}</select></label>
          <label><span className="section-title">Оценок на Fragrantica</span><input type="number" min="1" step="1" value={minRatings} placeholder="От любого числа" onChange={e => setMinRatings(/^[1-9]\d*$/.test(e.target.value) ? e.target.value : '')} /></label>
        </div>
        <div className="section-title filter-note-title">Подбор по нотам</div>
        <input className="filter-note-search" value={noteSearch} onChange={e => setNoteSearch(e.target.value)} placeholder="Найти ноту: ваниль, бергамот, уд..." />
        <label className="note-match-control"><span>Учитывать</span><select value={noteMatch} onChange={e => setNoteMatch(e.target.value as 'all' | 'any')}><option value="all">Все выбранные ноты</option><option value="any">Любую из выбранных нот</option></select></label>
        <div className="selected-note-chips">{selectedNotes.map(n => <button key={n.id} onClick={() => setSelectedNotes(prev => prev.filter(x => x.id !== n.id))}>{n.name} <X size={12} /></button>)}</div>
        <div className="note-options">{noteOptions.slice(0, 80).map(n => { const chosen = selectedNotes.some(x => x.id === n.id); return <button key={n.id} className={chosen ? 'chosen' : ''} onClick={() => setSelectedNotes(prev => chosen ? prev.filter(x => x.id !== n.id) : [...prev, { id: n.id, name: n.name_ru || n.name }])}>{n.name_ru || n.name}{chosen ? ' ✓' : ''}</button>; })}</div>
        <div className="filter-actions"><button onClick={clearFilters}>Сбросить фильтры</button><button className="primary-button" onClick={() => setFiltersOpen(false)}><Check size={15} /> Применить</button></div>
      </section>}
    </>}

    <nav className="section-tabs main-tabs" aria-label="Разделы">
      <button className={tab === 'catalog' ? 'selected' : ''} onClick={() => setTab('catalog')}><Droplets size={17} /> Каталог</button>
      <button className={tab === 'notes' ? 'selected' : ''} onClick={() => setTab('notes')}><Leaf size={17} /> Ноты</button>
      <button className={tab === 'favorites' ? 'selected' : ''} onClick={() => setTab('favorites')}><Heart size={17} /> Избранное <span className="nav-count">{favorites.length}</span></button>
      <button className={tab === 'profile' ? 'selected' : ''} onClick={() => setTab('profile')}><UserRound size={17} /> Профиль</button>
    </nav>

    {tab === 'catalog' && <section className="catalog">
      <div className="section-heading"><div><h2>{debounced ? 'Результаты поиска' : 'Каталог ароматов'}</h2><p>{loading ? 'Загрузка…' : `${result.total.toLocaleString('ru-RU')} ароматов`}</p></div>
        <label className="sort-control"><span>Сортировка</span><select value={sort} onChange={e => setSort(e.target.value)}><option value="popular">Популярные</option><option value="rating">По рейтингу</option><option value="name">По названию ↑</option><option value="name_desc">По названию ↓</option><option value="year">Сначала новые</option><option value="brand">По бренду</option></select></label>
      </div>
      {error && <div className="error">{error}</div>}
      {!loading && !error && result.items.length === 0 && <div className="empty"><BookOpen size={35} /><h3>Ароматы не найдены</h3><p>Попробуй другой запрос или сбрось фильтры.</p></div>}
      {renderCards(result.items)}
      {result.total > pageSize && <div className="pagination"><button disabled={offset === 0} onClick={() => setOffset(o => Math.max(0, o - pageSize))}><ArrowLeft size={17} /> Назад</button><span>{Math.floor(offset / pageSize) + 1} / {Math.ceil(result.total / pageSize)}</span><button disabled={offset + pageSize >= result.total} onClick={() => setOffset(o => o + pageSize)}>Далее <ArrowRight size={17} /></button></div>}
    </section>}

    {tab === 'notes' && <section className="catalog">
      <div className="section-heading"><div><h2>Энциклопедия нот</h2><p>{noteOptions.length} ингредиентов и аккордов</p></div></div>
      <div className="notes-search"><Search size={18} /><input value={noteSearch} onChange={e => setNoteSearch(e.target.value)} placeholder="Поиск нот..." /></div>
      <div className="notes-list">{noteOptions.map(n => <button key={n.id} onClick={() => openNote(n.id)}>
        {n.image_url ? <img className="note-thumb" src={n.image_url} alt={n.name_ru || n.name} loading="lazy" /> : <div className="note-symbol"><Leaf size={19} /></div>}
        <div><strong>{n.name_ru || n.name}</strong><small>{n.category_ru || n.category || 'Парфюмерная нота'}</small></div><ChevronRight size={17} />
      </button>)}</div>
    </section>}

    {tab === 'favorites' && <section className="catalog">
      <div className="section-heading"><div><h2>Избранное</h2><p>{favorites.length} сохранённых ароматов</p></div></div>
      {profileError && <div className="inline-message">{profileError}</div>}
      {favorites.length ? renderCards(favorites) : <div className="empty"><Heart size={35} /><h3>Пока ничего нет</h3><p>Нажимай на сердечко в карточке аромата, чтобы сохранить его здесь.</p></div>}
    </section>}

    {tab === 'profile' && <section className="catalog profile-page">
      <div className="profile-heading"><div className="profile-avatar"><UserRound size={27} /></div><div><span className="eyebrow">MY FRAGRANCE SPACE</span><h2>Мой профиль</h2><p>Личная парфюмерная библиотека</p></div></div>
      <div className="profile-stats">
        <div><Heart size={17} /><strong>{profile.favorites_count}</strong><span>Избранное</span></div>
        <div><Package size={17} /><strong>{profile.collection_count}</strong><span>Коллекция</span></div>
        <div><NotebookPen size={17} /><strong>{profile.journal_count}</strong><span>Записи</span></div>
      </div>
      <div className="profile-tabs"><button className={profileTab === 'collection' ? 'selected' : ''} onClick={() => setProfileTab('collection')}>Моя коллекция</button><button className={profileTab === 'journal' ? 'selected' : ''} onClick={() => setProfileTab('journal')}>Дневник впечатлений</button></div>
      {profileError && <div className="inline-message">{profileError}</div>}
      {profileTab === 'collection' && <>
        <div className="collection-hint">Добавляй ароматы в коллекцию из их подробных карточек: «Есть», «Пробовал» или «Хочу попробовать».</div>
        {collection.length ? <div className="profile-list">{collection.map(item => <div className="profile-list-item" key={item.id}>
          <button className="profile-list-open" onClick={() => openPerfume(item.id)}><Bottle url={item.image_url} name={item.name} /><span><strong>{item.name}</strong><small>{item.brand} · {item.status === 'owned' ? 'Есть' : item.status === 'tried' ? 'Пробовал' : 'Хочу попробовать'}</small></span><ChevronRight size={17} /></button>
          <button className="icon-action" title="Убрать из коллекции" onClick={() => setCollectionStatus(item.id, '')}><X size={16} /></button>
        </div>)}</div> : <div className="empty compact"><Package size={32} /><h3>Коллекция пока пуста</h3><p>Открой аромат и добавь его в свою коллекцию.</p></div>}
      </>}
      {profileTab === 'journal' && <>
        {journal.length ? <div className="journal-list">{journal.map(entry => <article className="journal-entry" key={entry.id}>
          <div className="journal-entry-head"><button onClick={() => openPerfume(entry.perfume_id)}><Bottle url={entry.image_url} name={entry.perfume_name} /><span><strong>{entry.perfume_name}</strong><small>{entry.brand} · {entry.worn_on || new Date(entry.created_at).toLocaleDateString('ru-RU')}</small></span></button><div className="journal-entry-actions"><button className="icon-action" title="Редактировать запись" onClick={() => startEditJournal(entry)}><Pencil size={15} /></button><button className="icon-action" title="Удалить запись" onClick={() => deleteJournal(entry.id)}><Trash2 size={16} /></button></div></div>
          <p>{entry.impression}</p>
          <div className="journal-badges">{entry.personal_rating && <span><Star size={12} /> {entry.personal_rating}/10</span>}{entry.longevity && <span>Стойкость: {entry.longevity}/10</span>}{entry.sillage && <span>Шлейф: {entry.sillage}/10</span>}{entry.season && <span>{entry.season}</span>}{entry.occasion && <span>{entry.occasion}</span>}</div>
        </article>)}</div> : <div className="empty compact"><NotebookPen size={32} /><h3>Дневник пока пуст</h3><p>Оставляй впечатления прямо в карточке каждого аромата.</p></div>}
      </>}
      {profile.mode === 'local' && <p className="local-profile-note">Сейчас открыт локальный профиль на твоём компьютере.</p>}
    </section>}

    <footer className="footer"><span>Твоя личная библиотека ароматов</span><span>Сохраняй то, что нравится</span></footer>

    {detail && <div className="backdrop" onClick={closePanels} role="presentation"><section className="sheet" role="dialog" aria-modal="true" aria-label={detail.name} onClick={e => e.stopPropagation()}>
      <div className="sheet-handle" /><button className="close-sheet" onClick={closePanels} aria-label="Закрыть"><X size={20} /></button>
      <div className="detail-header"><Bottle url={detail.image_url} name={detail.name} /><div><div className="perfume-brand">{detail.brand}</div><h2>{detail.name}</h2><p>{[concentrationLabel(detail.concentration), detail.release_year].filter(Boolean).join(' · ')}</p>{(detail.family_ru || detail.family) && <span className="family-pill">{detail.family_ru || detail.family}</span>}{detail.rating != null && <div className="detail-rating"><Star size={14} fill="currentColor" /> Fragrantica · {detail.rating.toLocaleString('ru-RU')}/5 {detail.vote_count != null && <small>({detail.vote_count.toLocaleString('ru-RU')} оценок)</small>}</div>}</div></div>
      <div className="detail-actions"><button className={favoriteIds.has(detail.id) ? 'saved' : ''} onClick={() => toggleFavorite(detail.id)}><Heart size={17} fill={favoriteIds.has(detail.id) ? 'currentColor' : 'none'} />{favoriteIds.has(detail.id) ? 'В избранном' : 'В избранное'}</button><label><Bookmark size={16} /><select value={detail.collection_status || ''} onChange={e => setCollectionStatus(detail.id, e.target.value as CollectionStatus | '')}><option value="">В коллекцию...</option><option value="owned">Есть у меня</option><option value="tried">Пробовал</option><option value="wishlist">Хочу попробовать</option></select></label></div>
      {(detail.description_ru || detail.description) && <p className="description">{detail.description_ru || detail.description}</p>}
      {detail.perfumers && <p><strong>Парфюмеры</strong> · {detail.perfumers}</p>}
      {detail.gender && <p><strong>Для кого</strong> · {genderLabels[detail.gender] || detail.gender}</p>}
      {detail.accords?.length > 0 && <p><strong>Аккорды</strong> · {detail.accords.map(a => a.name_ru).join(', ')}</p>}
      {detail.market_observations?.map(o => <p key={o.source}><strong>{sourceLabels[o.source] || o.source}</strong>{o.rating_value != null && ` · ${o.rating_value}/${o.rating_scale}`}{o.rating_count != null && ` · оценок: ${o.rating_count.toLocaleString('ru-RU')}`}{o.review_count != null && ` · отзывов: ${o.review_count.toLocaleString('ru-RU')}`}</p>)}
      <h3>Пирамида нот</h3>
      {([['top', 'Верхние ноты'], ['heart', 'Ноты сердца'], ['base', 'Базовые ноты'], ['unknown', 'Другие ноты']] as const).map(([id, title]) => {
        const notes = detail.notes.filter(n => n.pyramid === id);
        return notes.length ? <div key={id} className="pyramid-row"><div className="pyramid-heading"><Leaf size={17} />{title}</div><div className="note-tags">{notes.map(n => <button key={n.id} onClick={() => openNote(n.id)}>{n.image_url && <img src={n.image_url} alt="" />}<span>{n.name_ru || n.name}</span><ChevronRight size={13} /></button>)}</div></div> : null;
      })}
      {detail.notes.length === 0 && <p className="muted">Пирамида нот пока не добавлена.</p>}
      <section className="similar-section">
        <div className="similar-heading"><div><h3><ArrowLeftRight size={17} /> Похожие ароматы</h3></div></div>
        {similarMessage && <p className="muted">{similarMessage}</p>}
        {similarPerfumes.length ? <>
          <p className="muted">Совпадает не менее половины нот выбранного аромата.</p>
          <div className="similar-list">{similarPerfumes.slice(0, 3).map((p, index) => <button key={p.id} onClick={() => openPerfume(p.id)}>
            <span className="similar-rank">{index + 1}</span><Bottle url={p.image_url} name={p.name} /><span><strong>{p.name}</strong><small>{p.brand} · {p.relation_label}</small><small>Совпадение нот выбранного аромата: {p.note_similarity}% ({p.matched_note_count}/{p.source_note_count})</small><small>Общее сходство: {p.similarity_score}% · полнота сравнения: {p.evidence_coverage}%</small>{p.matched_notes.length > 0 && <small>Общие ноты: {p.matched_notes.join(', ')}</small>}</span><ChevronRight size={15} />
          </button>)}</div>
          {similarTotal > 3 && <button className="show-all-similar" onClick={() => { setShowAllSimilar(true); if (similarPerfumes.length === 3) void loadMoreSimilar(); }}><BookOpen size={16} /> Показать полный список похожих ароматов ({similarTotal}) <ArrowRight size={16} /></button>}
        </> : !similarMessage && <p className="muted">Ароматы с совпадением не менее половины нот пока не найдены.</p>}
        <p className="similar-disclaimer">Порядок учитывает пирамиду нот, аккорды, семейство и концентрацию. Полнота сравнения показывает, какая доля признаков известна для обоих ароматов.</p>
      </section>
      <section className="journal-form"><div className="journal-form-title"><NotebookPen size={18} /><div><strong>{editingJournalId ? 'Редактирование записи' : 'Мои впечатления'}</strong><small>{editingJournalId ? 'Измени сохранённое впечатление' : 'Можно добавлять новые записи после каждого знакомства с ароматом'}</small></div></div>
        <textarea value={journalText} onChange={e => setJournalText(e.target.value)} placeholder="Как раскрывается аромат? Что понравилось, а что нет?" rows={4} />
        <div className="journal-form-grid"><label>Моя оценка<select value={journalRating} onChange={e => setJournalRating(e.target.value)}><option value="">—</option>{Array.from({ length: 10 }, (_, i) => i + 1).map(n => <option key={n} value={n}>{n}/10</option>)}</select></label><label>Стойкость<select value={journalLongevity} onChange={e => setJournalLongevity(e.target.value)}><option value="">—</option>{Array.from({ length: 10 }, (_, i) => i + 1).map(n => <option key={n} value={n}>{n}/10</option>)}</select></label><label>Шлейф<select value={journalSillage} onChange={e => setJournalSillage(e.target.value)}><option value="">—</option>{Array.from({ length: 10 }, (_, i) => i + 1).map(n => <option key={n} value={n}>{n}/10</option>)}</select></label><label>Сезон<select value={journalSeason} onChange={e => setJournalSeason(e.target.value)}><option value="">—</option>{['Весна', 'Лето', 'Осень', 'Зима', 'Круглый год'].map(s => <option key={s}>{s}</option>)}</select></label><label>Случай<select value={journalOccasion} onChange={e => setJournalOccasion(e.target.value)}><option value="">—</option>{['Повседневный', 'Работа', 'Вечер', 'Свидание', 'Особый случай'].map(s => <option key={s}>{s}</option>)}</select></label><label>Дата использования<input type="date" value={journalDate} onChange={e => setJournalDate(e.target.value)} /></label></div>
        <button className="primary-button save-journal" disabled={!journalText.trim() || savingJournal} onClick={saveJournal}>{savingJournal ? 'Сохраняю...' : editingJournalId ? 'Обновить запись' : 'Добавить новую запись'} <Check size={16} /></button>
        {editingJournalId && <button className="cancel-journal-edit" onClick={cancelJournalEdit}>Отменить редактирование</button>}
        {profileError && <p className="inline-message">{profileError}</p>}
      </section>
    </section></div>}

    {note && <div className="backdrop note-backdrop" onClick={() => setNote(null)} role="presentation"><section className="sheet note-sheet" role="dialog" aria-modal="true" aria-label={note.name} onClick={e => e.stopPropagation()}>
      <div className="sheet-handle" /><button className="close-sheet" aria-label="Закрыть" onClick={() => setNote(null)}><X size={20} /></button>
      <div className="note-hero">{note.image_url ? <img className="note-detail-image" src={note.image_url} alt={note.name_ru || note.name} /> : <div><Leaf size={30} /></div>}<span>АРОМАТИЧЕСКАЯ НОТА</span><h2>{note.name_ru || note.name}</h2><p>{note.category_ru || note.category || 'Парфюмерия'}</p></div>
      <h3>Как пахнет?</h3><p className="description">{note.smell_ru || note.smell || 'Описание пока не добавлено.'}</p>{note.origin && <div className="muted">Происхождение: {note.origin}</div>}
      <h3>Встречается в ароматах</h3>{note.related_perfumes?.length ? <div className="related-perfumes">{note.related_perfumes.map(p => <button key={p.id} onClick={() => openPerfume(p.id)}><Bottle url={p.image_url} name={p.name} /><span><strong>{p.name}</strong><small>{p.brand}</small></span><ChevronRight size={15} /></button>)}</div> : <p className="muted">Пока нет связанных ароматов.</p>}
      <button className="show-perfumes" onClick={() => { setSelectedNotes([{ id: note.id, name: note.name_ru || note.name }]); setNoteMatch('all'); setNote(null); setTab('catalog'); }}>Показать все ароматы с этой нотой <ArrowRight size={17} /></button>
    </section></div>}

    {showAllSimilar && detail && <div className="backdrop similar-backdrop" onClick={() => setShowAllSimilar(false)} role="presentation"><section className="sheet similar-sheet" role="dialog" aria-modal="true" aria-label="Все похожие ароматы" onClick={e => e.stopPropagation()}>
      <div className="sheet-handle" /><button className="close-sheet" onClick={() => setShowAllSimilar(false)} aria-label="Закрыть"><X size={20} /></button>
      <span className="eyebrow">ПОДБОР ПО НОТАМ</span>
      <h2>Все похожие ароматы</h2>
      <p className="muted">Для {detail.brand} — {detail.name}. Найдено совпадений: {similarTotal}.</p>
      <div className="similar-list">{similarPerfumes.map((p, index) => <button key={p.id} onClick={() => { setShowAllSimilar(false); void openPerfume(p.id); }}>
        <span className="similar-rank">{index + 1}</span><Bottle url={p.image_url} name={p.name} /><span><strong>{p.name}</strong><small>{p.brand} · {p.relation_label}</small><small>Совпадение нот: {p.note_similarity}% ({p.matched_note_count}/{p.source_note_count})</small><small>Общее сходство: {p.similarity_score}% · полнота сравнения: {p.evidence_coverage}%</small>{p.matched_notes.length > 0 && <small>Общие ноты: {p.matched_notes.join(', ')}</small>}</span><ChevronRight size={15} />
      </button>)}</div>
      {similarMessage && <p className="muted">{similarMessage}</p>}
      {similarPerfumes.length < similarTotal && <button className="show-all-similar" disabled={loadingMoreSimilar} onClick={loadMoreSimilar}>{loadingMoreSimilar ? 'Загружаем…' : 'Показать ещё'}</button>}
      {!similarPerfumes.length && <p className="muted">Похожих ароматов пока не найдено.</p>}
    </section></div>}
  </main>;
}

export default App;
