; Exemplo próprio mais completo: MDC, primos, soma com laço e ponto flutuante
(defun mdc (a b)
  (while (!= b 0)
    (set resto (% a b))         ; 'resto' vira variável local da função
    (set a b)
    (set b resto))
  a)

(defun primo (n)
  (set d 2)
  (set eh 1)
  (while (<= (* d d) n)
    (if (== (% n d) 0) (set eh 0) 0)
    (set d (+ d 1)))
  (if (< n 2) 0 eh))

(begin
  (print (mdc 48 18))           ; 6

  ; imprime os primos menores que 20
  (set i 2)
  (while (< i 20)
    (if (primo i) (print i) 0)
    (set i (+ i 1)))

  ; soma de 1 a 100
  (set soma 0)
  (set k 1)
  (while (<= k 100)
    (set soma (+ soma k))
    (set k (+ k 1)))
  (print soma)                  ; 5050

  ; ponto flutuante
  (set raio 2.5)
  (set area (* 3.14 (* raio raio)))
  (print area)                  ; 19.625
  (print (- 10))                ; -10
)
