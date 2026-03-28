-- MySQL dump 10.13  Distrib 8.0.45, for Win64 (x86_64)
--
-- Host: localhost    Database: db_majujaya
-- ------------------------------------------------------
-- Server version	8.0.45

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `customer_addresses_clean`
--

DROP TABLE IF EXISTS `customer_addresses_clean`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `customer_addresses_clean` (
  `id` bigint DEFAULT NULL,
  `customer_id` bigint DEFAULT NULL,
  `address` text,
  `city` text,
  `province` text,
  `created_at` datetime DEFAULT NULL,
  UNIQUE KEY `idx_unique_cust_addr` (`customer_id`,`address`(100))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `customer_addresses_clean`
--

LOCK TABLES `customer_addresses_clean` WRITE;
/*!40000 ALTER TABLE `customer_addresses_clean` DISABLE KEYS */;
INSERT INTO `customer_addresses_clean` VALUES (1,1,'Jalan Mawar V, Rt 1/Rw 2','Bekasi','Jawa Barat','2026-03-01 14:24:00'),(2,3,'Jl Ababil Indah','Tangerang Selatan','Jawa Barat','2026-03-01 14:24:00'),(3,4,'Jl. Kemang Raya 1 No 3','Jakarta Pusat','Dki Jakarta','2026-03-01 14:24:00'),(4,6,'Astra Tower Jalan Yos Sudarso 12','Jakarta Utara','Dki Jakarta','2026-03-01 14:24:00');
/*!40000 ALTER TABLE `customer_addresses_clean` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-03-28  8:49:57
