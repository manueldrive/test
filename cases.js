/* Red Thread case catalogue: shared by the game, the TV and the website. One entry per case package. */
window.RT_CASES = [
  {id:'speckled', no:'0221', n:'The Speckled Band', where:'SURREY · 1883', meta:'2–6 detectives · 30 min · Medium', img:'cover-stoke-moran', line:'A locked room. A dying word. A whistle in the night.',
   overview:{facts:['1 victim', '4 suspects', '14 clues', '3 rounds'], faces:['suspect-roylott', 'suspect-helen', 'suspect-croft', 'suspect-price']},
   /* the TV slide for this case: everything it shows comes from the case's own files. Never the killer. */
   slide:{victim:['victim-julia', 'Julia Stoner', 'Died at Stoke Moran'],
     roles:{roylott:'Her stepfather', helen:'Her twin sister', croft:'The groundskeeper', price:'Her fiancé'},
     evidence:['R1', 'A5'], docs:['D1', 'D4'], board:['P1', 'P2', 'R1', 'A6', 'A4'],
     caps:{suspects:'Four people under one roof. Each had a reason.', evidence:'Seventeen clues across three rounds. Turn every one over.', documents:'A statement, an inquest, a will, a letter. Read between the lines.', board:'Pin what matters. Tie the threads. Name the killer.'}}},
  {id:'redheaded', no:'0222', n:'The Red-Headed League', where:'LONDON · 1890', meta:'4–6 detectives · 35 min · Easy', soon:1, hue:'210deg', line:'A pawnbroker paid to copy the encyclopaedia. Why?'},
  {id:'hound', no:'0223', n:'The Hound of the Baskervilles', where:'DARTMOOR · 1889', meta:'5–8 detectives · 45 min · Hard', soon:1, hue:'30deg', line:'A curse, a moor, and something that howls.'},
  {id:'express', no:'0224', n:'Death on the Midnight Express', where:'CALAIS · 1931', meta:'4–6 detectives · 40 min · Medium', soon:1, hue:'350deg', line:'Snowbound. Twelve passengers. One knife.'},
  {id:'lighthouse', no:'0225', n:'The Last Light at Gull Rock', where:'CORNWALL · 1952', meta:'3–5 detectives · 30 min · Medium', soon:1, hue:'190deg', line:'The lighthouse keeper never came down.'}
];
