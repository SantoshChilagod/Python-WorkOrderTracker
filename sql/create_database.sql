IF DB_ID('EmployeeManagementDB') IS NULL CREATE DATABASE EmployeeManagementDB;
GO
USE EmployeeManagementDB;
GO
IF OBJECT_ID('dbo.WorkOrders','U') IS NULL
CREATE TABLE dbo.WorkOrders (
    WorkOrderId INT IDENTITY(1,1) PRIMARY KEY,
    Title NVARCHAR(200) NOT NULL,
    Description NVARCHAR(MAX) NOT NULL,
    Priority NVARCHAR(20) NOT NULL,
    Status NVARCHAR(20) NOT NULL CONSTRAINT DF_WorkOrders_Status DEFAULT 'Open',
    AssignedTo NVARCHAR(100) NULL,
    CreatedDate DATETIME2 NOT NULL CONSTRAINT DF_WorkOrders_CreatedDate DEFAULT SYSDATETIME(),
    UpdatedDate DATETIME2 NULL
);
GO
