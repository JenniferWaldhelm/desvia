# Auditoria da base (14/12/2026)

Gerado por `coleta/auditar.py`. Só leitura; não usa IA nem altera dados.

## Indicadores

- Linhas: 1354 (ativas: 1345); empresas: 653
- CNPJ preenchido: 870 de 1354 (64%); empresas: 624 de 653 (96%)
- CNPJ com dígito verificador inválido: 0
- Fonte vazia: 0; data de verificação vazia: 0
- Mediana da idade da verificação (empresas): 26 dias; acima de 90 dias: 0
- Empresas com validade de licença: 404 de 653 (62%)
- Empresas com validade futura: 263; delas, dispensas (DLAE, DLAM, DILA): 124 de 263 (47%); licença prévia ou de instalação: 2
- Classe NBR 10004 preenchida (empresas): 17 de 653 (3%)
- Coordenada (empresas): 450 de 653 (69%); telefone: 594 de 653 (91%)
- Status da planilha diverge da validade: 52
- Validade sem número da licença: 11
- CNPJ ativo em mais de uma linha: 3 CNPJs

## Anomalias (IDs para consulta pontual)

### Dispensas exibidas com nome de licença (ajuste de redação)

- LDA-008 GRV Organização de Eventos Ltda (DLAM até 08/06/2034)
- LDA-022 J.V.S. Ferro Velho - ME (DLAE até 14/10/2030)
- LDA-025 Colet Ambiental - Coleta e Comércio de Óleo Usado  (DLAE até 31/08/2033)
- LDA-030 Kikopel Comércio de Aparas (Lucienne Souza) (DLAE até 14/12/2030)
- LDA-049 Engesol Engenharia e Soluções Ltda (DLAE até 06/01/2031)
- LDA-054 Estopas Ouro Branco (DLAM até 16/05/2029)
- LDA-076 Ativa Locação Ltda (DLAM até 07/10/2030)
- LDA-083 Eficaz Locadora Ltda – EPP (DLAM até 05/12/2035)
- LDA-086 F W Abreu – Comercial (Isonorte – Reciclagem de Is (DLAE até 08/11/2034)
- LDA-097 MCS Ambiental Desentupidora Ltda (Desentupidora Am (DLAM até 26/05/2032)
- LDA-098 Metálicos – Transporte, Comércio e Locação de Equi (DLAE até 06/11/2034)
- LDA-099 Patricia Vietze Antonelli Ltda (Desentupidora Se7e (DLAM até 12/04/2033)
- LDA-100 Prestadora de Serviço Mendes S/S Ltda ME (Prestado (DLAM até 28/10/2035)
- LDA-105 S.A.M Prestadora de Serviços Ltda (Imediata Soluçõ (DLAM até 16/08/2033)
- LDA-112 Esgocampo Limpeza Ambiental Ltda (Esgocampo Ambien (DLAM até 15/03/2033)
- LDA-122 Carvalho & Rodrigues Caçambas Ltda (DLAE até 11/12/2034)
- IBI-011 S. J. da Rocha (DLAE até 09/08/2033)
- IBI-015 Simone Teixeira de Oliveira Batista (DLAE até 21/11/2033)
- IBI-016 SCJ Óleos Agroindustrial Ltda (DLAE até 05/04/2032)
- IBI-028 JPL Ind. e Com. de Embalagens Ltda (DLAE até 21/05/2030)
- MGA-268 Reciclagem Santa Rosa Ltda (DLAE até 09/12/2031)
- MGA-272 GV Loquetti Desentupidora Ltda (Desentupidora Hidr (DLAE até 23/04/2034)
- MGA-273 M.R.P. Bravo - Ambiental - ME (DLAE até 10/03/2035)
- MGA-284 Pires Limpeza Ambiental Eireli (Pires Ambiental) (DLAE até 25/09/2032)
- MGA-290 Gomes & Souza Alumínios Ltda (SM Alumínios) (DLAE até 05/10/2032)
- ROL-021 PR Sucata do Gaúcho Ltda (Paraná Recicladora) (DLAE até 01/11/2034)
- ROL-022 Bianchini Recuperação de Materiais Plásticos Ltda (DLAE até 03/10/2031)
- CAM-007 Prefeitura de Cambé: aterro sanitário (DLAE até 30/04/2034)
- MGA-305 Associação de Agentes Ecológicos e Recicladores (C (DLAE até 11/02/2035)
- MGA-307 Kopp Comercial de Ferro Velho (DLAM até 18/01/2033)
- ROL-032 W A Marin Resíduos (DLAE até 02/05/2034)
- ARA-001 Faria e Faria Ltda (DLAE até 16/07/2034)
- ARA-002 Comércio de Ferro Velho Arapongas (Genaro G. Santa (DLAE até 07/07/2030)
- MGI-022 Avimaq Ferragens Ltda (DLAE até 27/01/2035)
- CAM-039 Cooperativa Recicla Brasil (DLAM até 26/07/2034)
- SAR-051 Brasil Insumos (DLAE até 12/06/2034)
- SAR-058 Multi Aco Comercio de Metais (Rosse & Rosse Ltda) (DLAE até 15/01/2031)
- SAR-059 Multiaco Comercio de Metais (Grc Comercio de Metai (DLAE até 28/06/2031)
- SAR-061 R J Desentupidora (DLAE até 08/11/2032)
- LDA-389 Daniel Arlindo (DLAE até 15/01/2031)
- LDA-391 A Impecavel Desentupidora (DLAE até 28/05/2034)
- LDA-395 Adriana Maria Andrade dos Santos (DLAE até 09/03/2033)
- LDA-398 Arena Metais (DLAE até 30/12/2033)
- LDA-403 Betel Ambiental Comercio de Sucatas (DLAE até 22/11/2032)
- LDA-422 Ferro Velho Gralha Azul (Silvano Aparecido de Ange (DLAE até 15/04/2034)
- LDA-423 Filipe Lourenco Bentlin Transporte (DLAE até 11/07/2033)
- LDA-432 Isa Ambiental (DLAE até 15/05/2032)
- LDA-435 Joao Leonardo dos Santos (DLAE até 15/03/2033)
- LDA-479 Zandona Cacambas Ltda (DLAE até 20/07/2033)
- MGA-361 Ivo Prado (DLAE até 14/02/2035)
- MGA-365 Aero Auto Fossa e Desentupidora (Auto Fossa e Dese (DLAE até 05/10/2032)
- MGA-369 Alltech Engenharia Ambiental e Ocupacional (Alltec (DLAE até 29/06/2033)
- MGA-372 Auto Fossa e Desentupidora Everest (DLAE até 22/03/2033)
- MGA-375 C L Metais (C. da Silva Lomes Ltda) (DLAE até 25/06/2034)
- MGA-395 Desentupidora Avanci Ltda (DLAE até 16/03/2033)
- MGA-406 Ferro Velho Maringa (Germojeschi Materiais Ferroso (DLAE até 19/12/2033)
- MGA-410 G L Costa Prestadora de Servicos Ltda (DLAE até 20/08/2034)
- MGA-414 Higieclean (DLAE até 25/10/2033)
- MGA-421 Leonardo da Silva Zbronski Sucatas Ltda. (DLAE até 12/06/2034)
- MGA-427 Milton Comercio de Metais (Silva & Silveira Ltda) (DLAE até 07/02/2034)
- MGA-434 Original Clean Desentupidora e Auto Fossa (Origina (DLAE até 04/04/2032)
- MGA-439 Plush Comercio de Papeis Ltda (DLAE até 29/09/2032)
- MGA-446 Reciclar (Bandeirantes Comercio de Papeis Ltda) (DLAE até 02/09/2032)
- MGA-449 Silva e Maia Manutencao (Silva Manutencao Ltda) (DLAE até 19/08/2034)
- APU-032 Bioverde Reciclagem Ltda (DLAE até 14/02/2033)
- APU-037 Ferro Velho Formigao (Formigao Ferragens Ltda) (DLAE até 07/12/2031)
- APU-038 Iberica Embalagens (Iberica Polimeros Ltda) (DLAE até 13/07/2033)
- APU-039 Iron Comercio de Sucatas e Ferragens (Iron Comerci (DLAE até 24/05/2033)
- APU-045 Lsk Coletas e Transportes (DLAE até 15/06/2034)
- APU-051 Peninsula Reciclaveis (DLAE até 29/01/2031)
- APU-052 Pinheiro Fertilizantes (DLAE até 12/04/2032)
- APU-053 Priscila Brito de Souza (Cacambas Wilson Brito) (DLAE até 20/10/2030)
- APU-057 Samplast Reciclagens (Apucaplast Reciclagens Ltda) (DLAE até 29/07/2034)
- APU-062 Uniao Fertilizantes (DLAE até 19/08/2032)
- ARA-006 Agaponi Hidro Ambiental (DLAE até 12/04/2031)
- ARA-009 Arapongas Kcamba (Arapongas Locacao de Cacambas Lt (DLAE até 03/09/2031)
- ARA-012 Batalha Pneus Comercio de Pneus Usados Ltda (DLAE até 12/04/2031)
- ARA-013 Bio Residuos de Arapongas Ltda (DLAE até 05/08/2031)
- ARA-017 Cacambao (Msl Transportes e Servicos de Cacamba Lt (DLAE até 06/02/2035)
- ARA-018 Cooperativa dos Recicladores da Cidade dos Passaro (DLAE até 22/11/2031)
- ARA-019 Cooperativa dos Recicladores da Zona Sul (DLAE até 21/09/2031)
- ARA-026 Fert Tech Industria e Comercio de Fertilizantes Lt (DLAE até 21/03/2032)
- ARA-027 Figueiredo Disk Terra (Figueiredo Servicos de Terr (DLAE até 23/02/2032)
- ARA-032 J Andrade de Souza Sucatas Ltda (DLAE até 18/09/2032)
- ARA-034 J a Q Teixeira Fidencio Arapongas (DLAE até 17/11/2034)
- ARA-035 L. a Coletas e Transportes (L . a Coletas e Transp (DLAE até 16/07/2033)
- ARA-036 Leplast Embalagens e Acessorios Ltda (DLAE até 17/11/2031)
- ARA-037 M Galuch Servicos (DLAE até 03/03/2032)
- ARA-044 Paulo Cesar de Faria & Cia Ltda (DLAE até 10/08/2034)
- ARA-045 Plastsul Reciclagem de Plasticos Ltda (DLAE até 29/09/2032)
- ARA-046 Reciclamais Sucatas Comercio de Metais Ltda (DLAE até 23/11/2033)
- ARA-051 So Cacamba Jumbo (DLAE até 05/06/2031)
- ARA-054 Terra Verde Solucoes (DLAE até 11/02/2033)
- ARA-056 Zechel Metais, Transportes e Servicos Ltda (DLAE até 20/05/2034)
- ARA-057 Zechelrecicla Comercio de Metais Ltda (DLAE até 01/04/2031)
- ROL-047 Biomix Industria e Comercio de Residuo de Madeira  (DLAE até 20/10/2032)
- ROL-053 Disk Cacamba Rolandia (M W Faria Disk Cacamba) (DLAE até 05/10/2032)
- ROL-057 Gamplast Extrusao e Injecao de Aces.plasticos P/mo (DLAE até 22/06/2033)
- ROL-060 Granplast (Acg Comercio de Plasticos Ltda) (DLAE até 13/11/2032)
- ROL-064 King Plasticos Reciclados Ltda (DLAE até 08/12/2030)
- ROL-074 Roland Estopas (Luis Antonio Mendes Junior Comerci (DLAE até 28/05/2031)
- ROL-075 Sucatao Rolandia Ltda (DLAE até 15/08/2032)
- ROL-076 Transmarin (Transportes Casado Ltda.) (DLAE até 17/07/2034)
- CAM-045 Ambiental Comercio e Coleta de Residuos Ltda (DLAE até 28/01/2031)
- CAM-051 Coopermarli (DLAE até 09/07/2034)
- CAM-058 Mfplast Industria e Comercio de Plasticos Ltda (DLAE até 19/12/2033)
- CAM-060 Robson Fernandes Locacao de Maquinas e Equipamento (DLAE até 30/11/2031)
- CAM-063 Xavantes Aluminios (Metais Xavantes Ltda) (DLAE até 18/07/2033)
- IBI-044 E M Teixeira Ltda (DLAE até 31/08/2033)
- IBI-045 Guna Industria de Materiais Plasticos (DLAE até 28/08/2031)
- IBI-046 Jakob Industria e Comercio de Metais Ltda (DLAE até 15/10/2034)
- IBI-049 Nor Materiais e Embalagens Plasticas (DLAE até 26/08/2031)
- IBI-050 Ps Recuperadora de Plasticos (DLAE até 24/03/2031)
- IBI-051 Reciclo Produtos Plasticos (Reciclo Industria de P (DLAE até 10/09/2031)
- IBI-054 Zanoni Industria e Comercio de Materiais Plasticos (DLAE até 23/09/2031)
- MGI-028 Kavuco Tyres (R M da Silva Comercio de Pneus Ltda) (DLAE até 20/05/2034)
- MGI-029 Limpida Ambiental (DLAE até 24/08/2033)
- MGI-030 Ll Reciclagem de Pneus e Transporte (Irmaos Silva  (DLAE até 03/08/2031)
- MGI-031 M M J Transportes e Servicos (M M J Transportes e  (DLAE até 30/05/2033)
- MGI-032 Mbp Borrachas e Pneu (Oliveira Borrachas Ltda) (DLAE até 06/07/2032)
- MGI-033 Sbr Borrachas (Sbr Comercio de Borrachas e Residuo (DLAE até 18/12/2030)
- MGI-036 Transk (K. R Transportes Ltda) (DLAE até 01/03/2034)
- JDS-010 Parana Recicla (Ls Metais Nobres Ltda) (DLAE até 23/03/2032)
- MRV-009 Ferro Velho Pulinopolis Ltda (DLAE até 24/10/2034)

### Licença prévia ou de instalação com validade futura

- LDA-068 Baldissera Central de Tratamento de Resíduos Sólid (LP)
- MGA-297 Rubber Clean Reciclagem Ltda (LP)

### Status da planilha diferente da validade

- LDA-048: validade 24/11/2026, planilha "Vencendo", calculado "Vencida"
- LDA-077: validade 13/04/2022, planilha "Vencendo", calculado "Vencida"
- LDA-078: validade 01/06/2025, planilha "Vencendo", calculado "Vencida"
- LDA-079: validade 10/02/2022, planilha "Vencendo", calculado "Vencida"
- LDA-080: validade 11/08/2025, planilha "Vencendo", calculado "Vencida"
- LDA-081: validade 22/09/2026, planilha "Vencendo", calculado "Vencida"
- LDA-089: validade 03/05/2026, planilha "Vencendo", calculado "Vencida"
- LDA-091: validade 29/04/2019, planilha "Vencendo", calculado "Vencida"
- LDA-094: validade 08/12/2019, planilha "Vencendo", calculado "Vencida"
- LDA-095: validade 09/04/2026, planilha "Vencendo", calculado "Vencida"
- LDA-101: validade 09/10/2019, planilha "Vencendo", calculado "Vencida"
- LDA-104: validade 13/12/2025, planilha "Vencendo", calculado "Vencida"
- LDA-106: validade 22/10/2026, planilha "Vencendo", calculado "Vencida"
- LDA-107: validade 03/12/2025, planilha "Vencendo", calculado "Vencida"
- LDA-109: validade 28/10/2016, planilha "Vencendo", calculado "Vencida"
- IBI-010: validade 12/04/2017, planilha "Vencendo", calculado "Vencida"
- IBI-017: validade 19/06/2025, planilha "Vencendo", calculado "Vencida"
- IBI-019: validade 21/05/2025, planilha "Vencendo", calculado "Vencida"
- IBI-020: validade 30/07/2017, planilha "Vencendo", calculado "Vencida"
- IBI-021: validade 01/08/2021, planilha "Vencendo", calculado "Vencida"
- IBI-022: validade 14/12/2015, planilha "Vencendo", calculado "Vencida"
- IBI-023: validade 02/05/2018, planilha "Vencendo", calculado "Vencida"
- IBI-024: validade 07/08/2007, planilha "Vencendo", calculado "Vencida"
- IBI-025: validade 23/01/2014, planilha "Vencendo", calculado "Vencida"
- IBI-026: validade 27/12/2013, planilha "Vencendo", calculado "Vencida"
- IBI-029: validade 08/08/2014, planilha "Vencendo", calculado "Vencida"
- IBI-031: validade 13/10/2025, planilha "Vencendo", calculado "Vencida"
- IBI-032: validade 26/05/2025, planilha "Vencendo", calculado "Vencida"
- IBI-033: validade 21/02/2024, planilha "Vencendo", calculado "Vencida"
- IBI-034: validade 27/10/2025, planilha "Vencendo", calculado "Vencida"
- MGA-257: validade 26/09/2026, planilha "Vencendo", calculado "Vencida"
- MGA-258: validade 30/08/2021, planilha "Vencendo", calculado "Vencida"
- MGA-261: validade 15/07/2025, planilha "Vencendo", calculado "Vencida"
- MGA-262: validade 13/08/2018, planilha "Vencendo", calculado "Vencida"
- MGA-263: validade 01/08/2021, planilha "Vencendo", calculado "Vencida"
- MGA-267: validade 06/11/2017, planilha "Vencendo", calculado "Vencida"
- MGA-269: validade 29/06/2026, planilha "Vencendo", calculado "Vencida"
- MGA-274: validade 21/08/2022, planilha "Vencendo", calculado "Vencida"
- MGA-277: validade 10/09/2018, planilha "Vencendo", calculado "Vencida"
- MGA-278: validade 01/09/2025, planilha "Vencendo", calculado "Vencida"
- MGA-281: validade 14/04/2018, planilha "Vencendo", calculado "Vencida"
- MGA-293: validade 27/06/2025, planilha "Vencendo", calculado "Vencida"
- ROL-020: validade 03/10/2025, planilha "Vencendo", calculado "Vencida"
- ROL-023: validade 13/01/2025, planilha "Vencendo", calculado "Vencida"
- CAM-008: validade 27/09/2024, planilha "Vencendo", calculado "Vencida"
- MGA-303: validade 31/10/2020, planilha "Vencendo", calculado "Vencida"
- ROL-033: validade 07/10/2026, planilha "Vencendo", calculado "Vencida"
- ROL-036: validade 29/05/2024, planilha "Vencendo", calculado "Vencida"
- LDA-430: validade 25/04/2016, planilha "Vencendo", calculado "Vencida"
- MGA-438: validade 29/09/2022, planilha "Vencendo", calculado "Vencida"
- ARA-047: validade 28/10/2022, planilha "Vencendo", calculado "Vencida"
- ROL-066: validade 28/05/2015, planilha "Vencendo", calculado "Vencida"

### CNPJ ativo em mais de uma linha

- 76282656001854: MGA-025 Secretaria Municipal de Limpez; MGA-068 Secretaria de Limpeza urbana
- 04878571000184: MGA-226 Cooperativa CooperCicla; MGA-305 Associação de Agentes Ecológic
- 12131437000143: APU-020 V. Farias; APU-063 V. Farias Reciclados

### CNPJ inválido


### Validade sem número

- MGI-001
- MGI-003
- MGI-006
- MGI-007
- MGI-009
- MGI-010
- MGI-011
- MGI-013
- MGI-017
- MGA-307
- CAM-069
