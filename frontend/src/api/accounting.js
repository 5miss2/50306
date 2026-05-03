import request from './request'

export function getReconciliationsApi(params) {
  return request({
    url: '/accounting/reconciliations',
    method: 'get',
    params
  })
}

export function getReconciliationDetailApi(id) {
  return request({
    url: `/accounting/reconciliations/${id}`,
    method: 'get'
  })
}

export function createReconciliationApi(data) {
  return request({
    url: '/accounting/reconciliations/create',
    method: 'post',
    data
  })
}

export function importCenterDataApi(id, data) {
  return request({
    url: `/accounting/reconciliations/${id}/import-center`,
    method: 'post',
    data
  })
}

export function confirmReconciliationApi(id) {
  return request({
    url: `/accounting/reconciliations/${id}/confirm`,
    method: 'post'
  })
}

export function getAdjustmentsApi(params) {
  return request({
    url: '/accounting/adjustments',
    method: 'get',
    params
  })
}
