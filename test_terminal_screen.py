from terminal_screen import Screen
s = Screen(4, 2)
s.write('abcdE')
assert s.render() == 'abcd\nE   '
s.write('\rX')
assert s.render() == 'abcd\nX   '
s.write('\nZ')
assert s.render() == 'X   \nZ   '
print('Screen tests passed')
