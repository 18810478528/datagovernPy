const table=$('#main_table').DataTable({
        "pageLength"  : 50,
        "bPaginate"   : true,
        "paging"      : true,
        "lengthChange": false,
        "searching"   : true,
        "ordering"    : true,
        "info"        : true,
        "autoWidth"   : false,
        "pagingType": "full_numbers",
        "bStateSave":true
});
const table_name = $('#table_name').text().replace(/(^\s*)|(\s*$)/g, "");
// 提示框
const tipBox = '<div class="alert alert-success alert-dismissible" style="width: 20%;position: fixed;margin-left: 20%;opacity: 0.8; z-index: 9999">\n' +
    '<button type="button" class="close" data-dismiss="alert" aria-hidden="true">×</button>\n' +
    '<i id="msg"></i>\n' + '</div>';
function alertTip (info) {
    $('#error').html(tipBox);
    $('#msg').html(info);
    $('.alert').fadeOut(5000)
}

$(function () {
  // 搜索框功能
  $('#input1').on( 'keyup', function () {
       const args1 = ($("#input1").val());
       table.search(args1).draw();
  } );
  const col_search = $('#col_search');
  const head = $('#main_table thead tr th');
  let htmlstr = '';
  for (let i=0;i<head.length;i++){
      let name = head.eq(i).text();
      htmlstr += '<input class="col_search" placeholder="'+name+'">';
      htmlstr += '<i style="display: none">'+i+'</i>'
  }

  $('.alert').fadeOut(5000);
});

//时间框
const enLang1 = {
            name: "en",
            month: ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"],
            weeks: ["SUN", "MON", "TUR", "WED", "THU", "FRI", "SAT"],
            times: ["Hour", "Minute", "Second"],
            timetxt: ["Time", "Start Time", "End Time"],
            backtxt: "Back",
            clear: "Clear",
            today: "Now",
            yes: "Confirm",
            close: "Close"
};
$("#add_Date_Created, .update_Date_Created").mousemove(function () {
    jeDate(this, {
        language: enLang1,
        onClose:false,
        format: "YYYY-MM-DD hh:mm:ss"
    });
});
