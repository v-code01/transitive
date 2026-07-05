# transitive: ordering people from a chain of comparisons

Given k-1 shuffled 'A is taller than B' facts fixing a strict order of k people,
the model is asked (multiple choice) who holds a rank. Extremum ranks (tallest,
shortest) can be found by a surface heuristic; the interior second rank needs the
full chain. Accuracy by chain length and rank, against the 1/k chance line.

## 1.5B

  rank        k=4     k=5     k=6     k=7     
  tallest     0.70    0.60    0.33    0.42    
  second      0.10    0.12    0.17    0.15    
  shortest    0.80    0.62    0.50    0.33    
  chance      0.25    0.20    0.17    0.14    

- at k=4: extremum ranks 0.750 vs interior (second) 0.100 (gap +0.650)

## 0.5B

  rank        k=4     k=5     k=6     k=7     
  tallest     0.40    0.23    0.17    0.28    
  second      0.53    0.30    0.17    0.20    
  shortest    0.05    0.05    0.12    0.15    
  chance      0.25    0.20    0.17    0.14    

- at k=4: extremum ranks 0.225 vs interior (second) 0.525 (gap -0.300)

