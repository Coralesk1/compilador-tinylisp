; Exemplo próprio: funções (defun), recursão e escopo local (let)
(defun quadrado (x) (* x x))

(defun fatorial (n)
  (if (<= n 1)
      1
      (* n (fatorial (- n 1)))))

(defun hipotenusa2 (a b)
  (let ((qa (quadrado a))
        (qb (quadrado b)))
    (+ qa qb)))

(begin
  (print (quadrado 7))          ; 49
  (print (fatorial 5))          ; 120
  (print (hipotenusa2 3 4))     ; 25
  (set x 1)
  (let ((x 100))                ; x local ao let esconde o x global
    (print x))                  ; 100
  (print x)                     ; 1
)
