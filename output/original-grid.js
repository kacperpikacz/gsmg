const gsmgGrid = (() => {
  const rows = [
    '00110200101103', '11210011102011', '11011102001001', '01102000011101',
    '02100011030110', '10011030103011', '10021100010300', '21104000001030',
    '00011201111102', '11211130110001', '11010003011011', '11110010201100',
    '02011101030110', '01201101102011'
  ];
  const size = rows.length;
  const index = (row, column) => row * size + column;
  const spiral = [];
  for (let first = 0, last = size - 1; first < last; first++, last--) {
    for (let row = first; row < last; row++) spiral.push(index(row, first));
    for (let col = first; col < last; col++) spiral.push(index(last, col));
    for (let row = last; row > first; row--) spiral.push(index(row, last));
    for (let col = last; col > first; col--) spiral.push(index(first, col));
  }
  const kinds = ['white', 'black', 'blue', 'yellow', 'near-white'];
  return { rows, size, index, spiral, kinds };
})();
