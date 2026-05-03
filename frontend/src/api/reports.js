import request from './request'

export function generateDailyReportApi(data) {
  return request({
    url: '/reports/daily/generate',
    method: 'post',
    data
  })
}

export function getDailyReportsApi(params) {
  return request({
    url: '/reports/daily',
    method: 'get',
    params
  })
}

export function getDailyReportDetailApi(id) {
  return request({
    url: `/reports/daily/${id}`,
    method: 'get'
  })
}

export function generateSalesReportApi(data) {
  return request({
    url: '/reports/sales/generate',
    method: 'post',
    data
  })
}

export function getSalesReportsApi(params) {
  return request({
    url: '/reports/sales',
    method: 'get',
    params
  })
}

export function getInventorySummaryApi() {
  return request({
    url: '/reports/inventory/summary',
    method: 'get'
  })
}

export function getDashboardDataApi() {
  return request({
    url: '/reports/dashboard',
    method: 'get'
  })
}
