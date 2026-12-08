argumentos <- commandArgs(trailingOnly = TRUE)

if (length(argumentos) != 1L) {
  stop("Uso: Rscript criba.R <limite>", call. = FALSE)
}

limite <- suppressWarnings(as.integer(argumentos[[1L]]))
if (is.na(limite) || limite < 0L) {
  stop("El límite debe ser un entero no negativo.", call. = FALSE)
}

es_primo <- rep(TRUE, limite + 1L)
if (limite >= 0L) {
  es_primo[[1L]] <- FALSE
}
if (limite >= 1L) {
  es_primo[[2L]] <- FALSE
}

raiz <- as.integer(floor(sqrt(limite)))
if (raiz >= 2L) {
  for (primo in seq.int(2L, raiz)) {
    if (es_primo[[primo + 1L]]) {
      multiplo <- primo * primo
      while (multiplo <= limite) {
        es_primo[[multiplo + 1L]] <- FALSE
        multiplo <- multiplo + primo
      }
    }
  }
}

cantidad <- 0L
if (limite >= 2L) {
  for (numero in seq.int(2L, limite)) {
    if (es_primo[[numero + 1L]]) {
      cantidad <- cantidad + 1L
    }
  }
}

cat("RESULT=", cantidad, "\n", sep = "")
