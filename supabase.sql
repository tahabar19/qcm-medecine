-- QCM Médecine : tables dans le projet Supabase « rafiq » (préfixe qcm_), rejouable.
-- Aucune politique RLS : la clé publique (anon) n'a aucun accès direct aux tables.
-- Le site de l'élève passe par deux fonctions : qcm_enregistrer (écrire une copie) et qcm_acces (épreuves ouvertes).
-- La page admin, sur le PC, lit tout avec la clé service (qui contourne RLS).

create table if not exists public.qcm_tentatives (
  id text primary key,
  data jsonb not null,
  termine boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create table if not exists public.qcm_config (cle text primary key, valeur jsonb not null);

alter table public.qcm_tentatives enable row level security;
alter table public.qcm_config enable row level security;
revoke all on public.qcm_tentatives, public.qcm_config from anon, authenticated;

-- Enregistre (ou met à jour) une copie. Une copie terminée ne peut plus être modifiée.
create or replace function public.qcm_enregistrer(t jsonb) returns text
language plpgsql security definer set search_path = public as $$
declare i text := t->>'id';
begin
  if i is null or i !~ '^[a-z0-9]{6,30}$' then raise exception 'identifiant invalide'; end if;
  if pg_column_size(t) > 400000 then raise exception 'copie trop volumineuse'; end if;
  if (select count(*) from qcm_tentatives) >= 5000 then raise exception 'limite atteinte'; end if;
  insert into qcm_tentatives (id, data, termine, updated_at)
  values (i, t, coalesce((t->>'termine')::boolean, false), now())
  on conflict (id) do update set data = excluded.data, termine = excluded.termine, updated_at = now()
    where qcm_tentatives.termine = false;
  return i;
end $$;

-- Épreuves ouvertes pour l'élève (réglées depuis la page admin), plus le résumé des tests rendus
-- (« faits » : nombre de passages, dernière note, questions justes, temps passé), pour que le site soit le même sur tous ses appareils.
-- Ses réponses n'en sortent que pour les tests dont l'admin a affiché la correction (« id=erreurs » ou « id=corrige »). Le journal, jamais.
create or replace function public.qcm_acces() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce((select valeur from qcm_config where cle = 'acces'), '{"ouverts": ["blanc-00"], "maj": 0}'::jsonb)
    || jsonb_build_object('faits', coalesce((
      select jsonb_object_agg(concours, jsonb_build_object('n', n, 'note', note, 'tempsS', temps, 'debut', debut, 'justes', justes, 'total', total)
        || case when (select valeur->'ouverts' from qcm_config where cle = 'acces') ?| array[concours || '=erreurs', concours || '=corrige']
             then jsonb_build_object('reponses', reponses) else '{}'::jsonb end) from (
        select distinct on (data->>'concours') data->>'concours' as concours,
          count(*) over (partition by data->>'concours') as n,
          data->'resultat'->'sur20' as note, data->'actifS' as temps, data->'debut' as debut, data->'reponses' as reponses,
          (select sum((m->>'justes')::int) from jsonb_array_elements(data->'resultat'->'matieres') m) as justes,
          (select sum((m->>'justes')::int + (m->>'faux')::int + (m->>'vides')::int) from jsonb_array_elements(data->'resultat'->'matieres') m) as total
        from qcm_tentatives where termine and data->>'concours' is not null
        order by data->>'concours', (data->>'debut')::numeric desc
      ) x), '{}'::jsonb))
$$;

revoke all on function public.qcm_enregistrer(jsonb), public.qcm_acces() from public;
grant execute on function public.qcm_enregistrer(jsonb), public.qcm_acces() to anon, authenticated;
