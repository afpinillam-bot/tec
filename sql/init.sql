CREATE DATABASE IF NOT EXISTS NormalizacionDB;
USE NormalizacionDB;

CREATE TABLE IF NOT EXISTS Dim_Sexo (
    id_sexo INT AUTO_INCREMENT PRIMARY KEY,
    descripcion VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS Dim_NivelEducativo (
    id_nivel INT AUTO_INCREMENT PRIMARY KEY,
    descripcion VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS Fact_Encuestados (
    id INT PRIMARY KEY,
    edad INT NOT NULL,
    ingreso_mensual DECIMAL(10,2) NOT NULL,
    anios_esc INT NOT NULL,
    id_nivel INT,
    id_sexo INT,
    FOREIGN KEY (id_nivel) REFERENCES Dim_NivelEducativo(id_nivel)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (id_sexo) REFERENCES Dim_Sexo(id_sexo)
        ON DELETE RESTRICT ON UPDATE CASCADE
);
