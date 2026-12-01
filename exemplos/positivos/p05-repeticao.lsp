; Exemplo 5 do enunciado: uso de repetição
(begin
  (set contador 1)
  (while (<= contador 10)
    (begin
      (print contador)
      (set contador (+ contador 1))
    )
  )
)
