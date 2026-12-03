
module Main where

import Text.Printf (printf)
import Text.Read (readMaybe)

-- Estructura de datos
data Equipo = Equipo
    { precio :: Double
    , stock :: Int
    , stockMinimo :: Int
    } deriving (Show)

-- Valor de cada equipo
valorEquipo :: Equipo -> Double
valorEquipo e =
    precio e * fromIntegral (stock e)

-- Valor total del inventario
valorInventario :: [Equipo] -> Double
valorInventario = sum . map valorEquipo

-- Total de unidades
totalUnidades :: [Equipo] -> Int
totalUnidades = sum . map stock

-- Equipos con stock bajo
equiposStockBajo :: [Equipo] -> [Equipo]
equiposStockBajo =
    filter (\e -> stock e > 0 &&
                  stock e < stockMinimo e)

-- Equipos sin stock
equiposSinStock :: [Equipo] -> [Equipo]
equiposSinStock =
    filter (\e -> stock e == 0)

-- Equipos disponibles
equiposDisponibles :: [Equipo] -> [Equipo]
equiposDisponibles =
    filter (\e -> stock e > 0 &&
                  stock e >= stockMinimo e)

-- Precio promedio
precioPromedio :: [Equipo] -> Double
precioPromedio [] = 0
precioPromedio equipos =
    sum (map precio equipos) /
    fromIntegral (length equipos)

-- Convertir datos enviados desde Python
convertirEquipo :: String -> Maybe Equipo
convertirEquipo linea =
    case words linea of
        [p, s, m] ->
            Equipo <$> readMaybe p
                   <*> readMaybe s
                   <*> readMaybe m
        _ -> Nothing

-- Generar resultados en formato JSON
generarReporte :: [Equipo] -> IO ()
generarReporte equipos = do

    putStrLn "{"

    printf "\"total_equipos\": %d,\n"
        (length equipos)

    printf "\"total_unidades\": %d,\n"
        (totalUnidades equipos)

    printf "\"valor_inventario\": %.2f,\n"
        (valorInventario equipos)

    printf "\"precio_promedio\": %.2f,\n"
        (precioPromedio equipos)

    printf "\"stock_bajo\": %d,\n"
        (length (equiposStockBajo equipos))

    printf "\"sin_stock\": %d,\n"
        (length (equiposSinStock equipos))

    printf "\"disponibles\": %d\n"
        (length (equiposDisponibles equipos))

    putStrLn "}"

-- Programa principal
main :: IO ()
main = do
    contenido <- getContents

    case traverse convertirEquipo
            (filter (not . null . words)
                    (lines contenido)) of

        Nothing ->
            ioError (userError "Datos invalidos")

        Just equipos ->
            generarReporte equipos
