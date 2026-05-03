import request from './request'

export function getInventoryApi(params) {
  return request({
    url: '/inventory',
    method: 'get',
    params
  })
}

export function getInventoryDetailApi(id) {
  return request({
    url: `/inventory/${id}`,
    method: 'get'
  })
}

export function createInventoryApi(data) {
  return request({
    url: '/inventory',
    method: 'post',
    data
  })
}

export function adjustInventoryApi(id, data) {
  return request({
    url: `/inventory/${id}/adjust`,
    method: 'post',
    data
  })
}

export function updateInventoryApi(id, data) {
  return request({
    url: `/inventory/${id}`,
    method: 'put',
    data
  })
}

export function getInventoryRecordsApi(params) {
  return request({
    url: '/inventory/records',
    method: 'get',
    params
  })
}

export function getInventoryChecksApi(params) {
  return request({
    url: '/inventory/checks',
    method: 'get',
    params
  })
}

export function getInventoryCheckDetailApi(id) {
  return request({
    url: `/inventory/checks/${id}`,
    method: 'get'
  })
}
