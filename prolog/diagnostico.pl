% TECH STOCK - Motor de programación lógica
:- use_module(library(http/json)).
:- dynamic equipo/4.

sin_stock(Codigo, Nombre) :- equipo(Codigo, Nombre, 0, _).
stock_bajo(Codigo, Nombre) :-
    equipo(Codigo, Nombre, Stock, Minimo), Stock > 0, Stock < Minimo.
disponible(Codigo, Nombre) :-
    equipo(Codigo, Nombre, Stock, Minimo), Stock > 0, Stock >= Minimo.
requiere_reposicion(Codigo, Nombre) :- sin_stock(Codigo, Nombre).
requiere_reposicion(Codigo, Nombre) :- stock_bajo(Codigo, Nombre).
cantidad_reposicion(Codigo, Cantidad) :-
    equipo(Codigo, _, Stock, Minimo), Cantidad is max(0, Minimo - Stock).
prioridad(Codigo, critica) :- sin_stock(Codigo, _).
prioridad(Codigo, alta) :- stock_bajo(Codigo, _).
prioridad(Codigo, normal) :- disponible(Codigo, _).
recomendacion(Codigo, 'Reposicion inmediata') :- prioridad(Codigo, critica).
recomendacion(Codigo, 'Programar compra de unidades') :- prioridad(Codigo, alta).
recomendacion(Codigo, 'Mantener control de inventario') :- prioridad(Codigo, normal).
diagnostico(Codigo, Nombre, Stock, Minimo, Prioridad, Cantidad, Recomendacion) :-
    equipo(Codigo, Nombre, Stock, Minimo), prioridad(Codigo, Prioridad),
    cantidad_reposicion(Codigo, Cantidad), recomendacion(Codigo, Recomendacion).

% Recibir datos JSON sin ejecutar texto procedente de MySQL como código.
cargar_equipo(D) :-
    assertz(equipo(D.codigo, D.nombre, D.stock, D.stock_minimo)).
main :-
    set_stream(user_input, encoding(utf8)),
    set_stream(user_output, encoding(utf8)),
    json_read_dict(user_input, Equipos),
    retractall(equipo(_, _, _, _)),
    maplist(cargar_equipo, Equipos),
    findall(_{codigo:C, nombre:N, stock:S, minimo:M, prioridad:P,
              cantidad:Q, recomendacion:R},
            diagnostico(C,N,S,M,P,Q,R), Resultados),
    json_write_dict(user_output, Resultados), nl.
