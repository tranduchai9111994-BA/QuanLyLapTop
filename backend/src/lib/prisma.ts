import 'dotenv/config';
import { PrismaClient } from '@prisma/client';
import { PrismaMssql } from '@prisma/adapter-mssql';

// 1 INSTANCE PrismaClient DUNG CHUNG cho toan bo backend - moi module import tu day (khong tu
// `new PrismaClient()` rieng), vi moi instance giu 1 connection pool rieng toi SQL Server; tao
// nhieu instance se lang phi ket noi va co the vuot gioi han ket noi cua database.
//
// Ket noi SQL Server qua driver JavaScript (adapter) thay cho file query_engine-windows.dll.node:
// file do khong co chu ky so nen bi Smart App Control cua Windows chan.
export const prisma = new PrismaClient({ adapter: new PrismaMssql(process.env.DATABASE_URL ?? '') });
