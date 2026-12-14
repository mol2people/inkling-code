# Stateful R REPL worker for bench.py --agentic --repl.
# Same length-prefixed framing as repl_worker.py: request is
#   <byte-length of code>\n<code>
# response is
#   <byte-length of response>\n<response JSON>
# State persists in .GlobalEnv across requests within one process.

esc <- function(s) {
  s <- gsub("\\", "\\\\", s, fixed = TRUE)
  s <- gsub('"', '\\"', s, fixed = TRUE)
  s <- gsub("\n", "\\n", s, fixed = TRUE)
  s <- gsub("\r", "\\r", s, fixed = TRUE)
  s <- gsub("\t", "\\t", s, fixed = TRUE)
  s
}

send <- function(status, out, err) {
  js <- paste0('{"status":"', status, '","stdout":"', esc(out),
               '","stderr":"', esc(err), '"}')
  writeLines(as.character(nchar(js, type = "bytes")), con = stdout())
  cat(js, file = stdout())
  flush(stdout())
}

f <- file("stdin", open = "rb")
userenv <- new.env(parent = .GlobalEnv)  # user code cannot clobber worker state
repeat {
  hdr <- readLines(f, n = 1)
  if (length(hdr) == 0) break
  n <- suppressWarnings(as.integer(hdr))
  if (is.na(n) || n < 0) break
  code <- rawToChar(readBin(f, "raw", n = n))
  Encoding(code) <- "UTF-8"
  warns <- character(0)
  res <- tryCatch({
    o <- withCallingHandlers(
      capture.output(eval(parse(text = code), envir = userenv)),
      warning = function(w) {
        warns <<- c(warns, conditionMessage(w))
        invokeRestart("muffleWarning")
      })
    list(status = "ok", out = paste(o, collapse = "\n"),
         err = paste(warns, collapse = "\n"))
  }, error = function(e) {
    list(status = "error", out = "", err = paste0(format(e), collapse = "\n"))
  })
  send(res$status, res$out, res$err)
}
