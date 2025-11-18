TRUNCATE TABLE chamadas RESTART IDENTITY CASCADE;
TRUNCATE TABLE atendimento RESTART IDENTITY CASCADE;
TRUNCATE TABLE cliente RESTART IDENTITY CASCADE;
TRUNCATE TABLE atendente RESTART IDENTITY CASCADE;

INSERT INTO atendente (name, role) VALUES
  ('Marina Costa', 'Especialista em Atendimento'),
  ('Pedro Alves', 'Supervisor de Operações'),
  ('Juliana Mendes', 'Analista de Suporte');

INSERT INTO cliente (name, role) VALUES
  ('João Pereira', 'Cliente Residencial'),
  ('Empresa Gás Fácil LTDA', 'Cliente Comercial'),
  ('Marcos Silva', 'Cliente Residencial');

INSERT INTO atendimento (
  cliente_id,
  atendente_id,
  subject,
  status,
  priority,
  tags,
  started_at,
  updated_at,
  closed_at,
  metrics
) VALUES
  (
    (SELECT id FROM cliente WHERE name = 'João Pereira'),
    (SELECT id FROM atendente WHERE name = 'Marina Costa'),
    'Dúvida sobre pressão baixa do gás',
    'closed',
    'high',
    'pressao_baixa,seguranca',
    '2025-10-06 09:05:00',
    '2025-10-06 09:25:00',
    '2025-10-06 09:25:00',
    '{"tempo_espera_seg": 48, "tempo_atendimento_seg": 1120}'
  ),
  (
    (SELECT id FROM cliente WHERE name = 'Empresa Gás Fácil LTDA'),
    (SELECT id FROM atendente WHERE name = 'Pedro Alves'),
    'Solicitação de manutenção preventiva',
    'in_progress',
    'medium',
    'manutencao,contrato',
    '2025-10-05 14:10:00',
    '2025-10-06 08:40:00',
    NULL,
    '{"tempo_espera_seg": 35, "tempo_atendimento_seg": 1860}'
  ),
  (
    (SELECT id FROM cliente WHERE name = 'Marcos Silva'),
    (SELECT id FROM atendente WHERE name = 'Juliana Mendes'),
    'Atualização de cadastro e fatura digital',
    'open',
    'low',
    'cadastro,fatura_digital',
    '2025-10-06 11:30:00',
    '2025-10-06 11:30:00',
    NULL,
    '{"tempo_espera_seg": 22, "tempo_atendimento_seg": 540}'
  );

INSERT INTO chamadas (
  atendimento_id,
  topic,
  started_at,
  ended_at,
  messages,
  meta,
  stars
) VALUES
  (
    (SELECT id FROM atendimento WHERE subject = 'Dúvida sobre pressão baixa do gás'),
    'Análise de queda de pressão na cozinha',
    '2025-10-06 09:05:00',
    '2025-10-06 09:25:00',
    'Marina: Bom dia, João! Aqui é a Marina da Comgás. Vi que você relatou uma queda de pressão no fogão, certo? João: Isso mesmo, Marina, ontem à noite o fogo ficou bem baixo. Marina: Entendi. Você chegou a notar cheiro de gás ou acionou algum equipamento diferente? João: Não, só estava cozinhando normalmente. Marina: Perfeito. Vou pedir que verifique se todos os registros estão totalmente abertos e, se possível, faça um teste rápido desligando e religando o aquecedor. João: Posso fazer agora, um instante. Marina: Claro, fico aguardando. João: Já fiz. O fogo melhorou um pouco. Marina: Ótimo! Pode ser acúmulo de ar na rede interna. Vou registrar uma visita técnica para amanhã entre 8h e 12h. João: Tudo bem, por favor confirme o horário por SMS. Marina: Já deixei agendado e você receberá a confirmação em instantes. Encaminhei também dicas de segurança e como agir se notar cheiro de gás. João: Excelente, muito obrigado pelo apoio. Marina: Eu que agradeço. Qualquer nova alteração, entre em contato, estamos aqui 24 horas.',
    '{"canal": "voz", "duracao_segundos": 1200, "modelo_stt": "whisper-turbo"}',
    9
  ),
  (
    (SELECT id FROM atendimento WHERE subject = 'Solicitação de manutenção preventiva'),
    'Planejamento de manutenção preventiva',
    '2025-10-05 14:15:00',
    '2025-10-05 14:50:00',
    'Pedro: Olá, aqui é o Pedro da equipe corporativa Comgás. Falo com a responsável da Gás Fácil? Cliente: Sim, bom dia. Pedro: Estamos revisando o cronograma de manutenção preventiva do seu parque industrial. Notei que a última inspeção completa foi há 10 meses. Cliente: Isso, inclusive gostaríamos de antecipar a próxima visita. Pedro: Perfeito, consigo uma janela na semana do dia 20. Podemos alinhar técnicos para avaliação de válvulas, teste de estanqueidade e atualização do plano de contingência. Cliente: Precisamos incluir também treinamento da equipe para acionamento de emergência. Pedro: Coloquei na pauta e enviarei um roteiro com os tópicos cobrados. Cliente: Excelente, pode encaminhar por e-mail. Pedro: E aproveito para lembrar do novo painel de leitura de consumo em tempo real. Posso habilitar? Cliente: Sim, será útil para monitorar o pico de produção. Pedro: Configurarei ainda hoje e enviarei as credenciais. Cliente: Agradeço demais. Pedro: Disponha, manteremos contato para confirmar o dia exato da visita.',
    '{"canal": "voz", "duracao_segundos": 2100, "modelo_stt": "whisper-turbo"}',
    7
  ),
  (
    (SELECT id FROM atendimento WHERE subject = 'Atualização de cadastro e fatura digital'),
    'Atualização cadastral e adesão à fatura digital',
    '2025-10-06 11:30:00',
    '2025-10-06 11:40:00',
    'Juliana: Olá Marcos, aqui é a Juliana da Comgás. Tudo bem? Marcos: Oi Juliana, tudo certo. Juliana: Recebemos sua solicitação para atualizar o endereço de e-mail e ativar a fatura digital. Posso confirmar os dados? Marcos: Claro, o novo e-mail é marcos.silva@dominio.com. Juliana: Perfeito, já atualizei. O próximo passo é enviar um código de verificação, pode checar sua caixa de entrada? Marcos: Um segundo... chegou, o código é 483921. Juliana: Obrigada. Fatura digital ativada, você receberá um PDF resumido e o link interativo com histórico completo. Marcos: Ótimo, queria também saber se posso baixar as últimas 12 contas. Juliana: Pode sim, vou disparar um pacote consolidado agora mesmo. Marcos: Muito obrigado. Juliana: Eu que agradeço. Qualquer dúvida adicional, estamos à disposição pelo app ou telefone.',
    '{"canal": "voz", "duracao_segundos": 600, "modelo_stt": "whisper-turbo"}',
    8
  );