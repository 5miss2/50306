import request from './request'

export function getPrescriptionsApi(params) {
  return request({
    url: '/prescriptions',
    method: 'get',
    params
  })
}

export function getPrescriptionApi(id) {
  return request({
    url: `/prescriptions/${id}`,
    method: 'get'
  })
}

export function createPrescriptionApi(data) {
  return request({
    url: '/prescriptions',
    method: 'post',
    data
  })
}

export function updatePrescriptionApi(id, data) {
  return request({
    url: `/prescriptions/${id}`,
    method: 'put',
    data
  })
}

export function deletePrescriptionApi(id) {
  return request({
    url: `/prescriptions/${id}`,
    method: 'delete'
  })
}

export function reviewPrescriptionApi(id, data) {
  return request({
    url: `/prescriptions/${id}/review`,
    method: 'post',
    data
  })
}
