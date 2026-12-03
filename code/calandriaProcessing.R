# filter 6s TIFFs 
matched_files <- list.files(
 path = "./LOOP-CAC/2026-10-12",
 pattern = "_img05_6s\\.tiff$",
 recursive = TRUE,
 full.names = TRUE
 )

# copy to new folder in project directory
dir.create("./tiffs", showWarnings = FALSE)
file.copy(from = matched_files, to = "./tiffs")

# rename files
old_files <- list.files(path = "./tiffs", pattern = "\\.tiff$", full.names = TRUE)
new_files <- gsub(pattern = "LOOP-CAC", replacement = "5", x = old_files) ## replace string elements
new_files <- gsub(pattern = "T", replacement = "_", x = new_files)
for (i in 1:length(new_files)) {
  datetime <- substr(new_files[i],11,25)
  unix <- as.numeric(as.POSIXct(datetime, format = "%Y%m%d_%H%M%S", tz = "America/Chicago"))
  new_files[i] <- gsub(pattern = "img05_6s", replacement = as.character(unix), x = new_files[i])
}

file.rename(from = old_files, to = new_files)
