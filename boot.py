#makes a backup of the prev data to ensure none is lost
source = open("log.csv", "r")
data = source.read()
source.close()

backup = open("backup.csv", "w")
backup.write(data)
backup.close()
