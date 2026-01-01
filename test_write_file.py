from functions.write_file import write_file

write_file("calculator", "pkg", "wait, this is a directory")
print("\n-----------------------------------------------------------\n")
write_file("calculator", "lorem.txt", "wait, this isn't lorem ipsum")
print("\n-----------------------------------------------------------\n")
write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet")
print("\n-----------------------------------------------------------\n")
write_file("calculator", "/tmp/temp.txt", "this should not be allowed")
print("\n-----------------------------------------------------------\n")
