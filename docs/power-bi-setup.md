# Power BI setup

## 1. Build in Power BI Desktop

1. Get data -> SQL Server or MySQL.
2. Build clean fact/dimension tables, relationships and DAX measures.
3. Save the `.pbix` or PBIP project.

## 2. Publish

Home -> Publish -> choose a workspace. Power BI Desktop alone does not give
the agent a cloud dataset ID; the published semantic model does.

## 3. Gateway

If SQL Server/MySQL is on a local or office network, install and configure
the on-premises data gateway, add the data source, enter credentials in
Power BI Service, and configure scheduled refresh or DirectQuery.

## 4. Entra app

Create an app registration/service principal, enable the required Power BI
tenant settings, and add the app to the workspace with the least role that
supports your operations. DAX execution also needs dataset read/build access
and the Dataset Execute Queries tenant setting.

## 5. Configure `.env`

```env
POWERBI_WORKSPACE_ID=
POWERBI_DATASET_ID=
ENTRA_TENANT_ID=
ENTRA_CLIENT_ID=
ENTRA_CLIENT_SECRET=
POWERBI_ALLOW_REFRESH=false
```

Enable refresh only after testing DAX and refresh status.
